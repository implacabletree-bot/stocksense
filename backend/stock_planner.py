import math

def calculate_stock_plan(
    current_stock: float,
    forecast_7days: list, # list of dicts [{"date": ..., "sales": float}, ...]
    residual_std: float,
    service_level_z: float = 1.645, # 95% service level
    lead_time_days: float = 2.0
) -> dict:
    """
    Computes stock planning metrics:
    - total_forecast_7d: Sum of 7-day forecast sales
    - avg_daily_forecast: Average daily forecast sales
    - safety_stock: Stock buffer for 95% service level over lead time
    - target_stock_level: total_forecast_7d + safety_stock
    - recommended_reorder_qty: Max(0, target_stock_level - current_stock)
    - days_of_stock_left: current_stock / avg_daily_forecast
    - risk_level: HIGH (<3 days), MEDIUM (3-7 days), LOW (>=7 days)
    """
    daily_sales = [float(item["sales"]) for item in forecast_7days]
    total_forecast_7d = sum(daily_sales)
    avg_daily_forecast = total_forecast_7d / max(1, len(daily_sales))

    # Safety stock math: Z * sigma * sqrt(lead_time)
    safety_stock = service_level_z * max(1.0, residual_std) * math.sqrt(lead_time_days)
    safety_stock = round(safety_stock, 1)

    target_stock_level = total_forecast_7d + safety_stock

    # Recommended reorder qty rounded up to whole units
    net_needed = target_stock_level - current_stock
    recommended_reorder_qty = int(math.ceil(max(0.0, net_needed)))

    # Days of stock left
    if avg_daily_forecast > 1e-4:
        days_of_stock_left = round(current_stock / avg_daily_forecast, 1)
    else:
        days_of_stock_left = 999.0

    # Risk level definition
    if days_of_stock_left < 3.0:
        risk_level = "HIGH"
    elif days_of_stock_left < 7.0:
        risk_level = "MEDIUM"
    else:
        risk_level = "LOW"

    return {
        "current_stock": round(current_stock, 1),
        "total_forecast_7d": round(total_forecast_7d, 1),
        "avg_daily_forecast": round(avg_daily_forecast, 1),
        "safety_stock": safety_stock,
        "target_stock_level": round(target_stock_level, 1),
        "recommended_reorder_qty": recommended_reorder_qty,
        "days_of_stock_left": days_of_stock_left,
        "risk_level": risk_level
    }
