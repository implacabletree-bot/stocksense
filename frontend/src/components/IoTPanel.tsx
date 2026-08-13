import React, { useEffect, useState } from 'react';
import { Cpu, Wifi, Battery, Zap } from 'lucide-react';

interface IoTDevice {
  device_id: string;
  product: string;
  weight_grams: number;
  unit_weight_grams: number;
  calculated_stock: number;
  battery_pct: number;
  last_updated_at: string;
}

interface IoTPanelProps {
  onTelemetryUpdated: () => void;
}

const BACKEND_BASE = (import.meta.env.VITE_API_BASE || 'http://localhost:8000/api').replace(/\/api$/, '');

export const IoTPanel: React.FC<IoTPanelProps> = ({ onTelemetryUpdated }) => {
  const [devices, setDevices] = useState<IoTDevice[]>([]);
  const [simulating, setSimulating] = useState<boolean>(false);
  const [lastEvent, setLastEvent] = useState<string | null>(null);

  const fetchDevices = async () => {
    try {
      const res = await fetch(`${BACKEND_BASE}/api/iot/devices`);
      if (res.ok) {
        const data = await res.json();
        setDevices(data.connected_devices || []);
      }
    } catch (err) {
      console.error("Failed to fetch IoT devices", err);
    }
  };

  useEffect(() => {
    fetchDevices();
    const timer = setInterval(fetchDevices, 10000);
    return () => clearInterval(timer);
  }, []);

  const handleSimulatePick = async (product: string, itemsTaken: number) => {
    setSimulating(true);
    try {
      const res = await fetch(`${BACKEND_BASE}/api/iot/simulate?product=${encodeURIComponent(product)}&items_taken=${itemsTaken}`, {
        method: 'POST'
      });
      if (res.ok) {
        const data = await res.json();
        setLastEvent(`Picked -${itemsTaken} units of ${product}. New stock: ${data.new_stock}`);
        await fetchDevices();
        onTelemetryUpdated();
      }
    } catch (err) {
      console.error("Simulate pick error", err);
    } finally {
      setSimulating(false);
    }
  };

  return (
    <div className="glass-card rounded-2xl p-5 sm:p-6 border border-slate-800 shadow-xl space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-800 pb-3">
        <div className="flex items-center gap-3">
          <div className="p-2.5 bg-sky-500/20 text-sky-400 rounded-xl border border-sky-500/30">
            <Cpu className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h3 className="text-base font-bold text-white">IoT Smart Shelf Weight Sensors</h3>
              <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-semibold bg-sky-500/10 text-sky-400 border border-sky-500/20">
                <Wifi className="w-3 h-3 animate-pulse" /> ESP32 + HX711 Live Telemetry
              </span>
            </div>
            <p className="text-xs text-slate-400">
              Smart store shelves continuously transmit weight load-cell telemetry to automatically compute on-hand stock.
            </p>
          </div>
        </div>

        {/* Live Simulation Button */}
        <button
          onClick={() => handleSimulatePick("Fresh Milk 1L", 5)}
          disabled={simulating}
          className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-sky-600 hover:bg-sky-500 text-white text-xs font-semibold shadow-md transition disabled:opacity-50 self-start sm:self-auto"
        >
          <Zap className={`w-3.5 h-3.5 ${simulating ? 'animate-bounce' : ''}`} />
          <span>{simulating ? 'Simulating...' : 'Simulate Customer Item Pick (-5 Milk)'}</span>
        </button>
      </div>

      {lastEvent && (
        <div className="p-2.5 bg-sky-500/10 border border-sky-500/20 text-sky-300 text-xs rounded-lg flex items-center justify-between">
          <span>⚡ Live Telemetry Event: {lastEvent}</span>
          <span className="text-[10px] text-slate-400 font-mono">Real-time Stock Updated</span>
        </div>
      )}

      {/* Grid of IoT Devices */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
        {devices.map((dev) => (
          <div key={dev.device_id} className="bg-slate-900/80 p-3.5 rounded-xl border border-slate-800 hover:border-slate-700 transition">
            <div className="flex items-center justify-between border-b border-slate-800 pb-2 mb-2">
              <span className="text-xs font-mono font-semibold text-sky-400">{dev.device_id}</span>
              <div className="flex items-center gap-1 text-[10px] text-slate-400">
                <Battery className="w-3 h-3 text-emerald-400" />
                <span>{dev.battery_pct}%</span>
              </div>
            </div>

            <p className="text-sm font-bold text-white">{dev.product}</p>
            
            <div className="mt-2 grid grid-cols-2 gap-2 text-xs font-mono">
              <div className="bg-slate-950/60 p-2 rounded border border-slate-800">
                <span className="text-[10px] text-slate-500 block font-sans">Sensor Weight</span>
                <span className="text-slate-300 font-semibold">{dev.weight_grams}g</span>
              </div>
              <div className="bg-slate-950/60 p-2 rounded border border-slate-800">
                <span className="text-[10px] text-slate-500 block font-sans">Computed Stock</span>
                <span className="text-emerald-400 font-bold">{dev.calculated_stock} units</span>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
