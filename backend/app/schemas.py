from pydantic import BaseModel
from typing import List, Dict, Optional

class StockUpdateRequest(BaseModel):
    current_stock: float

class ProductForecastSummary(BaseModel):
    product: str
    current_stock: float
    total_forecast_7d: float
    avg_daily_forecast: float
    safety_stock: float
    recommended_reorder_qty: int
    days_of_stock_left: float
    risk_level: str # HIGH, MEDIUM, LOW
    mae_lstm: float
    mae_naive: float
    improvement_pct: float
    residual_std: float

class ProductChartPoint(BaseModel):
    date: str
    actual: Optional[float] = None
    forecast: Optional[float] = None
    upper_bound: Optional[float] = None
    lower_bound: Optional[float] = None

class ProductDetailResponse(BaseModel):
    product: str
    historical_45d_actual: float
    forecast_7d_total: float
    stock_plan: Dict
    chart_data: List[ProductChartPoint]
    metrics: Dict

class BacktestOverallResponse(BaseModel):
    overall: Dict
    by_product: Dict
    trained_at: str
    dataset_records: int
    products_count: int
