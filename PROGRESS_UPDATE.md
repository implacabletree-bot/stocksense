# StockSense — Round 2 Official Progress Update 🚀📊

> **Project Name**: StockSense  
> **Team Name**: StockSense AI & IoT Team  
> **Repository**: [https://github.com/GanatejaDyaga/stocksense](https://github.com/GanatejaDyaga/stocksense)  
> **Round 2 Submission**: AI Demand Forecasting & Smart Shelf IoT Integration for Small Retailers  
> **Scientific Citation**: Inspired by *Gołąbek, Senge & Neumann (2020)*, arXiv:2008.08522  

---

## 🏆 Executive Summary & Round 2 Milestones Achieved

During Round 2 development, **StockSense** evolved from concept to a fully functional, end-to-end Minimum Viable Product (MVP) integrating **PyTorch AI Demand Forecasting** with **IoT Smart Shelf Hardware Telemetry**.

### Key Round 2 Achievements:
1. **Shared PyTorch LSTM Model**: Trained a single neural network across 15 store SKUs, achieving **+28.0% MAE improvement** over traditional same-weekday-last-week ($t-7$) guessing.
2. **IoT Smart Shelf Hardware Bridge**: Built ESP32 micro-controller weight telemetry integration (`/api/iot/telemetry`) using HX711 load-cell sensors to convert shelf weight into real-time stock counts.
3. **Restock Stock Planner**: Automated 95% service-level safety stock calculation ($Z = 1.645$) and real-time **HIGH / MEDIUM / LOW** stockout risk badges.
4. **Full-Stack Web MVP**: Responsive React + TypeScript + Tailwind CSS dashboard with Recharts interactive 45-day history and 7-day forecast confidence bands.
5. **Verified Unit Tests & Documentation**: 5/5 backend unit tests passed; complete Docker Compose setup shipped.

---

## 🔬 Benchmark Performance & Walk-Forward Test Results

Evaluated on a 60-day out-of-sample walk-forward test across 10,950 daily sales records:

| Metric | Shared PyTorch LSTM | Naive Baseline ($t-7$) | Improvement % |
| :--- | :---: | :---: | :---: |
| **Mean Absolute Error (MAE)** | **8.81 units** | 12.25 units | **+28.0% Accuracy Gain** |
| **Root Mean Square Error (RMSE)** | **15.30 units** | 20.22 units | **+24.3% Error Reduction** |
| **Mean Absolute Pct Error (MAPE)** | **11.86%** | 17.11% | **+30.7% Error Reduction** |

### Per-Product MAE Gain Highlights:
- **Laundry Detergent**: +34.9% gain
- **Fresh Milk 1L**: +33.2% gain
- **Russet Potatoes**: +32.3% gain
- **Eggs 12-Pack**: +31.9% gain
- **Fresh Chicken Breast**: +31.9% gain

---

## 🔌 Hardware & IoT Smart Shelf Integration

```mermaid
graph LR
    SubGraph1[Smart Store Shelves] --> A[ESP32 Microcontroller + HX711]
    A -->|Weight Telemetry in Grams| B[FastAPI IoT Gateway /api/iot/telemetry]
    B -->|Calculated Item Stock Count| C[SQLite Database & State Manager]
    C -->|Auto Stock Update| D[PyTorch Shared LSTM Restock Engine]
    D --> E[React Real-Time Dashboard]
```

---

## 📋 Round 2 Deliverables Checklist

- [x] **GitHub Repository**: Pushed and structured with `.gitignore`, `Dockerfile`, and `docker-compose.yml`.
- [x] **Working MVP**: FastAPI PyTorch backend + Vite React TypeScript frontend online at `localhost:5173`.
- [x] **IoT Hardware & Sensor Telemetry**: ESP32 weight-scale gateway & real-time stock sync.
- [x] **Progress Update**: Comprehensive Round 2 summary & benchmarks.
- [x] **Demo & Pitch**: Live 3-minute click-path script in `DEMO.md` and 60s pitch in `PITCH.md`.

---

## 🛣️ Round 3 & Future Roadmap

1. **Physical POS Integration**: Connect directly with Square and Shopify POS APIs.
2. **Multi-Hub Inventory Transfers**: Rebalance stock between neighboring store locations before placing vendor reorders.
3. **Perishable Shelf-Life Limits**: Incorporate food expiration countdowns directly into safety stock math.
