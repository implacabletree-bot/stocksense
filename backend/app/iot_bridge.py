import time
from typing import Dict, Optional
from pydantic import BaseModel

class IoTTelemetryPayload(BaseModel):
    device_id: str
    product: str
    weight_grams: float
    unit_weight_grams: float = 1000.0 # default 1kg per unit
    battery_pct: Optional[float] = 99.0
    rssi_dbm: Optional[int] = -65

class SmartShelfDevice:
    def __init__(self, device_id: str, product: str, unit_weight_grams: float):
        self.device_id = device_id
        self.product = product
        self.unit_weight_grams = unit_weight_grams
        self.last_weight_grams = 0.0
        self.last_stock_count = 0
        self.last_updated_at = None
        self.battery_pct = 100.0

    def process_reading(self, weight_grams: float) -> int:
        self.last_weight_grams = max(0.0, weight_grams)
        # Calculate stock count from measured weight
        stock_count = max(0, int(round(self.last_weight_grams / max(1.0, self.unit_weight_grams))))
        self.last_stock_count = stock_count
        self.last_updated_at = time.strftime("%Y-%m-%d %H:%M:%S")
        return stock_count

class IoTDeviceRegistry:
    def __init__(self):
        self.devices: Dict[str, SmartShelfDevice] = {}

    def register_default_devices(self):
        defaults = [
            ("SHELF-ESP32-MILK-01", "Fresh Milk 1L", 1000.0),
            ("SHELF-ESP32-BREAD-02", "Whole Wheat Bread", 500.0),
            ("SHELF-ESP32-EGGS-03", "Eggs 12-pack", 700.0),
            ("SHELF-ESP32-BANANA-04", "Organic Bananas 1kg", 1000.0),
            ("SHELF-ESP32-SODA-05", "Soft Drink 2L", 2000.0),
            ("SHELF-ESP32-RICE-06", "Jasmine Rice 5kg", 5000.0),
        ]
        for dev_id, prod, unit_w in defaults:
            self.devices[dev_id] = SmartShelfDevice(dev_id, prod, unit_w)

    def process_telemetry(self, payload: IoTTelemetryPayload) -> Dict:
        dev_id = payload.device_id
        if dev_id not in self.devices:
            self.devices[dev_id] = SmartShelfDevice(
                dev_id, payload.product, payload.unit_weight_grams
            )
        
        device = self.devices[dev_id]
        stock_count = device.process_reading(payload.weight_grams)
        device.battery_pct = payload.battery_pct or 98.0

        return {
            "device_id": dev_id,
            "product": payload.product,
            "weight_grams": payload.weight_grams,
            "unit_weight_grams": payload.unit_weight_grams,
            "calculated_stock": stock_count,
            "battery_pct": device.battery_pct,
            "rssi_dbm": payload.rssi_dbm,
            "updated_at": device.last_updated_at
        }

    def get_all_device_statuses(self) -> list:
        statuses = []
        for dev_id, dev in self.devices.items():
            statuses.append({
                "device_id": dev_id,
                "product": dev.product,
                "weight_grams": dev.last_weight_grams,
                "unit_weight_grams": dev.unit_weight_grams,
                "calculated_stock": dev.last_stock_count,
                "battery_pct": dev.battery_pct,
                "last_updated_at": dev.last_updated_at or "Connected"
            })
        return statuses

iot_registry = IoTDeviceRegistry()
iot_registry.register_default_devices()
