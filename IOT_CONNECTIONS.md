# StockSense IoT Smart Shelf Hardware & Connections Guide 🔌🤖

This guide explains how to wire, calibrate, and program the **ESP32 + HX711 Load Cell Smart Shelf Weight Sensor** that connects physical store shelves to the **StockSense AI Demand Forecasting backend**.

---

## 🛠 Required Hardware Components

1. **Microcontroller**: ESP32 NodeMCU (Wi-Fi enabled) or ESP8266.
2. **Weight Amplifier**: HX711 24-Bit Analog-to-Digital Converter (ADC) Module.
3. **Load Cell Sensor**: 5kg, 10kg, or 50kg Bar Load Cell (depending on product category).
4. **Power Supply**: 5V micro-USB or LiPo battery pack.
5. **Breadboard & Jumper Wires**.

---

## 🔌 Pin Connections & Wiring Schematic

### 1. Load Cell $\rightarrow$ HX711 Amplifier Module

| Load Cell Wire Color | HX711 Pin | Description |
| :--- | :--- | :--- |
| **Red** | **E+** | Excitation Positive (+5V) |
| **Black** | **E-** | Excitation Negative (GND) |
| **White** | **A-** | Signal Negative |
| **Green** | **A+** | Signal Positive |

---

### 2. HX711 Module $\rightarrow$ ESP32 Microcontroller

| HX711 Pin | ESP32 Pin | Description |
| :--- | :--- | :--- |
| **VCC** | **3.3V / 5V** | Power Supply |
| **GND** | **GND** | Ground |
| **DT (Data)** | **GPIO 16** | Data Line |
| **SCK (Clock)**| **GPIO 4** | Serial Clock Line |

---

## 📡 Hardware Connection Architecture

```
 +------------------+            +-----------------+            +--------------------+
 |  Product Shelf   |            |  HX711 24-Bit   |            |  ESP32 Wi-Fi MCU   |
 |  (Load Cell 5kg) | ===[4-Wire]===> | Amplifier Module| ===[DT/SCK]===> | (Wi-Fi Connected)  |
 +------------------+            +-----------------+            +---------+----------+
                                                                          |
                                                                  [HTTP POST JSON]
                                                                          |
                                                                          v
                                                              +-----------------------+
                                                              | StockSense Backend    |
                                                              | /api/iot/telemetry    |
                                                              +-----------------------+
```

---

## 💻 ESP32 C++ Arduino Firmware Code

Save and flash the following sketch to your ESP32 using the Arduino IDE:

```cpp
#include <WiFi.h>
#include <HTTPClient.h>
#include "HX711.h"

// 1. Wi-Fi Configuration
const char* ssid = "STORE_WIFI_SSID";
const char* password = "STORE_WIFI_PASSWORD";

// 2. StockSense Backend Gateway URL
const char* serverUrl = "http://192.168.1.100:8000/api/iot/telemetry";

// 3. HX711 Pins & Calibration
const int LOADCELL_DOUT_PIN = 16;
const int LOADCELL_SCK_PIN = 4;
HX711 scale;

// Calibration factor (units per gram)
float calibration_factor = -420.5; 
const char* DEVICE_ID = "SHELF-ESP32-MILK-01";
const char* PRODUCT_NAME = "Fresh Milk 1L";
float UNIT_WEIGHT_GRAMS = 1000.0; // 1kg per carton

void setup() {
  Serial.begin(115200);
  WiFi.begin(ssid, password);
  
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWi-Fi Connected!");

  scale.begin(LOADCELL_DOUT_PIN, LOADCELL_SCK_PIN);
  scale.set_scale(calibration_factor);
  scale.tare(); // Zero out empty shelf weight
}

void loop() {
  if (WiFi.status() == WL_CONNECTED) {
    float weight_grams = scale.get_units(10); // Average 10 readings
    if (weight_grams < 0) weight_grams = 0;

    HTTPClient http;
    http.begin(serverUrl);
    http.addHeader("Content-Type", "application/json");

    String jsonPayload = "{";
    jsonPayload += "\"device_id\":\"" + String(DEVICE_ID) + "\",";
    jsonPayload += "\"product\":\"" + String(PRODUCT_NAME) + "\",";
    jsonPayload += "\"weight_grams\":" + String(weight_grams, 1) + ",";
    jsonPayload += "\"unit_weight_grams\":" + String(UNIT_WEIGHT_GRAMS, 1) + ",";
    jsonPayload += "\"battery_pct\":98.5";
    jsonPayload += "}";

    int httpResponseCode = http.POST(jsonPayload);
    Serial.print("Telemetry Sent! Response Code: ");
    Serial.println(httpResponseCode);

    http.end();
  }
  delay(15000); // Transmit every 15 seconds
}
```

---

## ⚖️ Tare Calibration Procedure

1. **Zero Calibration (Tare)**:
   Power on the shelf with zero items on it. The firmware automatically calls `scale.tare()` to subtract shelf wood/plastic weight.
2. **Item Count Math**:
   When items are added or removed, the backend converts total measured weight into item count:
   $$\text{Stock Count} = \left\lfloor \frac{W_{\text{measured}}}{W_{\text{unit}}} \right\rfloor$$
3. **Low-Stock Alert Trigger**:
   When items are picked off the shelf and stock drops below 3 days of forecasted demand, StockSense immediately triggers a **HIGH Stockout Risk alert** on the shopkeeper's dashboard!
