export interface ProductForecastSummary {
  product: string;
  current_stock: number;
  total_forecast_7d: number;
  avg_daily_forecast: number;
  safety_stock: number;
  recommended_reorder_qty: number;
  days_of_stock_left: number;
  risk_level: 'HIGH' | 'MEDIUM' | 'LOW';
  mae_lstm: number;
  mae_naive: number;
  improvement_pct: number;
  residual_std: number;
}

export interface ChartPoint {
  date: string;
  actual: number | null;
  forecast: number | null;
  upper_bound: number | null;
  lower_bound: number | null;
}

export interface ProductDetailResponse {
  product: string;
  historical_45d_actual: number;
  forecast_7d_total: number;
  stock_plan: {
    current_stock: number;
    total_forecast_7d: number;
    avg_daily_forecast: number;
    safety_stock: number;
    target_stock_level: number;
    recommended_reorder_qty: number;
    days_of_stock_left: number;
    risk_level: 'HIGH' | 'MEDIUM' | 'LOW';
  };
  chart_data: ChartPoint[];
  metrics: {
    mae_lstm: number;
    mae_naive: number;
    rmse_lstm: number;
    rmse_naive: number;
    mape_lstm: number;
    mape_naive: number;
    improvement_pct: number;
    residual_std: number;
  };
}

export interface BacktestOverallResponse {
  overall: {
    mae_lstm: number;
    mae_naive: number;
    rmse_lstm: number;
    rmse_naive: number;
    mape_lstm: number;
    mape_naive: number;
    improvement_pct: number;
  };
  by_product: Record<string, {
    mae_lstm: number;
    mae_naive: number;
    rmse_lstm: number;
    rmse_naive: number;
    mape_lstm: number;
    mape_naive: number;
    improvement_pct: number;
    residual_std: number;
  }>;
  trained_at: string;
  dataset_records: number;
  products_count: number;
}
