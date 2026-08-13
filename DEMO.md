# StockSense: 3-Minute Live Demo Script 🎬⚡

Follow this step-by-step click path to give judges a flawless live demonstration in **under 3 minutes**.

---

## ⏱️ Minute 0:00 – 0:45: Introduction & System Overview

1. **Open Dashboard**:
   Navigate to `http://localhost:5173`.
2. **Set the Stage**:
   - Point out the header: *"StockSense is built for small shopkeepers, inspired by Gołąbek, Senge & Neumann (2020). Rather than training 15 separate models, it uses ONE shared PyTorch LSTM across all store SKUs."*
3. **Show Top KPI Cards**:
   - Highlight the **Total Active SKUs (15)**, **High Stockout Risk Items**, and the headline metric: **+28.0% Overall Accuracy Gain over Naive Guessing**.

---

## ⏱️ Minute 0:45 – 1:30: Backtest Accuracy Panel & Stock Table

1. **Backtest Panel**:
   - Point to the green bar chart: *"Notice how every single product—from Fresh Milk to Detergent—achieved a 20% to 35% reduction in forecasting error compared to same-weekday-last-week guessing."*
2. **Sortable Inventory Table**:
   - Click the **Stockout Risk** header to sort products by risk level.
   - Point out items flagged with <span style="color:red">HIGH RISK (&lt;3d)</span> (e.g. Milk or Soft Drinks).
   - Explain the columns: **On-Hand Stock**, **7-Day Forecast**, **Safety Stock (95% service level)**, **Recommended Order Qty**, **Days Left**, and **Accuracy Gain**.

---

## ⏱️ Minute 1:30 – 2:15: Interactive Inline Editing & Forecast Chart

1. **Inline Stock Editing**:
   - Hover over the **On-Hand Stock** for `Fresh Milk 1L` (currently low stock ~18 units, HIGH risk).
   - Click the pencil icon / number, change it to `250`, and hit Enter.
   - Watch the table instantly update: `Fresh Milk 1L` switches from <span style="color:red">HIGH RISK</span> to <span style="color:green">STOCKED (&ge;7d)</span>, and Recommended Order Qty drops to `0`.
2. **Product Demand Line Chart**:
   - Click on the `Fresh Milk 1L` row to focus the chart.
   - Show the solid blue line (Past 45 Days Actual Sales) and the dashed emerald line (7-Day PyTorch Autoregressive Forecast).
   - Point out the shaded emerald band: *"This shaded region is our 95% confidence interval derived from out-of-sample backtest residual error."*

---

## ⏱️ Minute 2:15 – 3:00: Custom CSV Upload & Retraining

1. **Upload CSV Modal**:
   - Click **Upload CSV** in the header.
   - Select a custom sales CSV or drag & drop.
2. **Live Retrain Trigger**:
   - Click **Retrain Model**.
   - Watch the animated spinner: *"The FastAPI backend retrains the PyTorch LSTM across all products and re-evaluates the walk-forward backtest in real-time."*
3. **Wrap Up**:
   - Emphasize the core value: *"In under 3 minutes, a shopkeeper goes from raw sales history to an automated, scientifically-backed daily order list that prevents both stockouts and food waste."*
