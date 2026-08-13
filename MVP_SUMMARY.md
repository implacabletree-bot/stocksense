# StockSense Round 2 MVP Specification & Validation Summary 📦✨

This document summarizes the **Minimum Viable Product (MVP)** deliverables for **StockSense**, submitted for Round 2 competition judging.

---

## 🌟 MVP Features Included

### 1. PyTorch Shared LSTM Restocking Engine
- **Cross-SKU Generalization**: Trains **one shared neural network** across 15 store SKUs simultaneously.
- **7-Day Autoregressive Demand Horizon**: Predicts 1-day ahead using 14-day history, sliding recursively over 7 days.
- **Safety Stock Buffer**: Dynamically computes 95% service-level safety stock ($Z = 1.645$) from out-of-sample walk-forward residual standard deviation $\sigma_e$.

### 2. IoT Smart Shelf Load Cell Sensor Integration
- **Live Hardware Telemetry**: Accepts weight sensor inputs from ESP32 + HX711 smart shelf scales via `/api/iot/telemetry`.
- **Automatic Stock Sync**: Automatically converts weight ($W$) to unit stock count and updates store inventory in real-time.
- **Interactive Live Simulator**: Built-in "Simulate Customer Pick" feature allowing live demonstration without physical hardware connected.

### 3. Interactive Web Dashboard UI
- **Sortable Inventory Table**: Instant visibility into stock levels, 7-day demand, safety stock, recommended order qty, days left, and risk badges (**HIGH**, **MEDIUM**, **LOW**).
- **Inline Stock Editing**: Double-click or edit current stock inline; updates persist in SQLite database.
- **Recharts Line Chart & Confidence Bands**: Plots 45 days actual sales + 7-day forecast + shaded 95% confidence intervals.
- **Backtest Accuracy Panel**: Displays measured MAE improvement % over naive same-weekday-last-week guessing.
- **CSV Upload Modal**: Custom store dataset ingestion & live model retraining trigger.

---

## 📊 Measured Benchmark Summary

```
Overall Shared LSTM MAE : 8.81 units
Overall Naive (t-7) MAE : 12.25 units
Overall Accuracy Gain   : +28.0% MAE Reduction
Backend Pytest Suite    : 5/5 PASSED (100%)
Frontend Vite Build     : PASSED (732ms)
```

---

## 🚀 How to Run & Verify the MVP

```bash
# Clone and launch via Docker Compose
git clone https://github.com/GanatejaDyaga/stocksense.git
cd stocksense
docker-compose up --build
```

- **Live Dashboard**: [http://localhost:5173](http://localhost:5173)
- **FastAPI API & IoT Gateway**: [http://localhost:8000/docs](http://localhost:8000/docs)
