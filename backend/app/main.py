import os
import io
import pandas as pd
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict

from app.schemas import (
    StockUpdateRequest,
    ProductForecastSummary,
    ProductDetailResponse,
    BacktestOverallResponse
)
from app.state import AppStateManager
from app.iot_bridge import iot_registry, IoTTelemetryPayload
from model.lstm_forecaster import forecast_7days_autoregressive
from stock_planner import calculate_stock_plan

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
state_mgr = AppStateManager(base_dir=BASE_DIR)

app = FastAPI(
    title="StockSense API & IoT Smart Shelf Gateway",
    description="Demand Forecasting & Inventory Stock Planning Backend using Shared PyTorch LSTM + IoT Smart Shelf Telemetry",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    state_mgr.initialize_system(force_retrain=False)

@app.get("/")
def read_root():
    return {
        "app": "StockSense API & IoT Smart Shelf Gateway",
        "status": "online",
        "iot_connected_devices": len(iot_registry.devices),
        "paper_citation": "Gołąbek, Senge & Neumann (2020), Demand Forecasting using Long Short-Term Memory Neural Networks",
        "last_trained_at": state_mgr.last_trained_at
    }

# ==================== IoT SMART SHELF ENDPOINTS ====================

@app.post("/api/iot/telemetry")
def receive_iot_telemetry(payload: IoTTelemetryPayload):
    """
    Ingests weight sensor telemetry from ESP32 / Arduino HX711 Load Cell Smart Shelf.
    Converts measured weight into on-hand item count and updates store stock.
    """
    res = iot_registry.process_telemetry(payload)
    # Update product stock in database automatically
    state_mgr.set_stock(payload.product, float(res["calculated_stock"]))
    return {
        "status": "success",
        "message": f"Updated {payload.product} stock to {res['calculated_stock']} via IoT device {payload.device_id}",
        "telemetry": res
    }

@app.get("/api/iot/devices")
def list_iot_devices():
    return {
        "connected_devices": iot_registry.get_all_device_statuses()
    }

@app.post("/api/iot/simulate")
def simulate_iot_event(product: str = "Fresh Milk 1L", items_taken: int = 5):
    """
    Simulates a customer picking items off the smart shelf (reducing weight).
    """
    dev = None
    for d in iot_registry.devices.values():
        if d.product == product:
            dev = d
            break
    
    if not dev:
        dev = iot_registry.devices.get("SHELF-ESP32-MILK-01")

    cur_stock = state_mgr.get_stock(dev.product)
    new_stock = max(0, int(cur_stock - items_taken))
    new_weight = new_stock * dev.unit_weight_grams

    payload = IoTTelemetryPayload(
        device_id=dev.device_id,
        product=dev.product,
        weight_grams=new_weight,
        unit_weight_grams=dev.unit_weight_grams,
        battery_pct=96.5,
        rssi_dbm=-62
    )

    res = iot_registry.process_telemetry(payload)
    state_mgr.set_stock(dev.product, float(new_stock))

    return {
        "event": "customer_item_pick",
        "simulated_product": dev.product,
        "items_taken": items_taken,
        "new_stock": new_stock,
        "telemetry": res
    }

# ==================== REST & FORECAST ENDPOINTS ====================

@app.post("/api/upload")
async def upload_csv(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are supported.")
    
    contents = await file.read()
    try:
        df = pd.read_csv(io.BytesIO(contents))
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid CSV format: {str(e)}")

    required_cols = {"date", "product", "sales"}
    if not required_cols.issubset(set(df.columns)):
        raise HTTPException(
            status_code=400,
            detail=f"CSV missing required columns: {required_cols - set(df.columns)}. Required: date, product, sales"
        )

    df.to_csv(state_mgr.active_csv_path, index=False)
    metrics = state_mgr.train_and_evaluate()
    return {
        "message": "CSV uploaded successfully and model retrained.",
        "records": len(df),
        "products": int(df["product"].nunique()),
        "metrics": metrics
    }

@app.post("/api/train", response_model=BacktestOverallResponse)
def train_model():
    metrics = state_mgr.train_and_evaluate()
    df = state_mgr.load_active_df()
    return {
        "overall": metrics["overall"],
        "by_product": metrics["by_product"],
        "trained_at": state_mgr.last_trained_at,
        "dataset_records": len(df),
        "products_count": int(df["product"].nunique())
    }

@app.get("/api/forecast", response_model=List[ProductForecastSummary])
def get_all_forecasts():
    df = state_mgr.load_active_df()
    products = sorted(df["product"].unique())
    backtest = state_mgr.backtest_results or {}
    by_prod_metrics = backtest.get("by_product", {})

    summaries = []
    for prod in products:
        prod_df = df[df["product"] == prod]
        forecast_7d = forecast_7days_autoregressive(
            state_mgr.model, state_mgr.scaler, prod_df
        )

        cur_stock = state_mgr.get_stock(prod)
        prod_metric = by_prod_metrics.get(prod, {})
        res_std = prod_metric.get("residual_std", 10.0)

        plan = calculate_stock_plan(cur_stock, forecast_7d, residual_std=res_std)

        summaries.append({
            "product": prod,
            "current_stock": plan["current_stock"],
            "total_forecast_7d": plan["total_forecast_7d"],
            "avg_daily_forecast": plan["avg_daily_forecast"],
            "safety_stock": plan["safety_stock"],
            "recommended_reorder_qty": plan["recommended_reorder_qty"],
            "days_of_stock_left": plan["days_of_stock_left"],
            "risk_level": plan["risk_level"],
            "mae_lstm": prod_metric.get("mae_lstm", 0.0),
            "mae_naive": prod_metric.get("mae_naive", 0.0),
            "improvement_pct": prod_metric.get("improvement_pct", 0.0),
            "residual_std": res_std
        })

    return summaries

@app.get("/api/forecast/{product}")
def get_product_detail(product: str):
    df = state_mgr.load_active_df()
    prod_df = df[df["product"] == product].sort_values("date").reset_index(drop=True)
    if len(prod_df) == 0:
        raise HTTPException(status_code=404, detail=f"Product '{product}' not found in active dataset.")

    backtest = state_mgr.backtest_results or {}
    by_prod_metrics = backtest.get("by_product", {})
    prod_metric = by_prod_metrics.get(product, {})
    res_std = prod_metric.get("residual_std", 10.0)

    hist_45 = prod_df.tail(45).copy()
    forecast_7d = forecast_7days_autoregressive(
        state_mgr.model, state_mgr.scaler, prod_df
    )

    cur_stock = state_mgr.get_stock(product)
    plan = calculate_stock_plan(cur_stock, forecast_7d, residual_std=res_std)

    chart_data = []
    for idx, row in hist_45.iterrows():
        dt_str = pd.to_datetime(row["date"]).strftime("%Y-%m-%d")
        act_val = float(row["sales"])
        chart_data.append({
            "date": dt_str,
            "actual": act_val,
            "forecast": None,
            "upper_bound": None,
            "lower_bound": None
        })

    margin = 1.645 * res_std
    for item in forecast_7d:
        fc_val = float(item["sales"])
        chart_data.append({
            "date": item["date"],
            "actual": None,
            "forecast": fc_val,
            "upper_bound": round(fc_val + margin, 1),
            "lower_bound": round(max(0.0, fc_val - margin), 1)
        })

    return {
        "product": product,
        "historical_45d_actual": float(hist_45["sales"].sum()),
        "forecast_7d_total": plan["total_forecast_7d"],
        "stock_plan": plan,
        "chart_data": chart_data,
        "metrics": prod_metric
    }

@app.patch("/api/stock/{product}")
def update_product_stock(product: str, req: StockUpdateRequest):
    state_mgr.set_stock(product, req.current_stock)
    df = state_mgr.load_active_df()
    prod_df = df[df["product"] == product]
    if len(prod_df) > 0:
        forecast_7d = forecast_7days_autoregressive(
            state_mgr.model, state_mgr.scaler, prod_df
        )
        backtest = state_mgr.backtest_results or {}
        prod_metric = backtest.get("by_product", {}).get(product, {})
        res_std = prod_metric.get("residual_std", 10.0)
        plan = calculate_stock_plan(req.current_stock, forecast_7d, residual_std=res_std)
    else:
        plan = {"current_stock": req.current_stock}

    return {
        "message": f"Updated stock for {product} to {req.current_stock}",
        "product": product,
        "stock_plan": plan
    }
