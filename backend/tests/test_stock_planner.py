from stock_planner import calculate_stock_plan

def test_stock_plan_high_risk():
    # 7 day forecast = 700 (100/day). Current stock = 150 (1.5 days stock -> HIGH risk)
    forecast_7days = [{"date": f"2026-01-0{i+1}", "sales": 100} for i in range(7)]
    current_stock = 150.0
    residual_std = 15.0

    plan = calculate_stock_plan(current_stock, forecast_7days, residual_std)
    
    assert plan["risk_level"] == "HIGH"
    assert plan["days_of_stock_left"] == 1.5
    assert plan["total_forecast_7d"] == 700.0
    assert plan["recommended_reorder_qty"] > 550 # target stock (700 + safety) - 150

def test_stock_plan_low_risk():
    # 7 day forecast = 70 (10/day). Current stock = 100 (10 days stock -> LOW risk)
    forecast_7days = [{"date": f"2026-01-0{i+1}", "sales": 10} for i in range(7)]
    current_stock = 100.0
    residual_std = 2.0

    plan = calculate_stock_plan(current_stock, forecast_7days, residual_std)
    
    assert plan["risk_level"] == "LOW"
    assert plan["days_of_stock_left"] == 10.0
    assert plan["recommended_reorder_qty"] == 0 # stock exceeds target level
