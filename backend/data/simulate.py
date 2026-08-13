import os
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_simulated_sales(
    start_date="2024-01-01",
    num_days=730,
    output_path=None,
    seed=42
):
    np.random.seed(seed)
    
    # 15 grocery products with base demand, total 2-yr linear trend (-20% to +30%), and weekly pattern
    products_config = {
        "Fresh Milk 1L": {
            "base": 120,
            "trend": 0.05,
            "weekly": [0.90, 0.92, 0.95, 0.98, 1.10, 1.15, 1.00],
            "promo_prob": 0.06
        },
        "Whole Wheat Bread": {
            "base": 95,
            "trend": 0.15,
            "weekly": [0.95, 0.95, 0.98, 1.00, 1.08, 1.12, 0.92],
            "promo_prob": 0.08
        },
        "Eggs 12-pack": {
            "base": 80,
            "trend": 0.10,
            "weekly": [0.92, 0.94, 0.96, 0.98, 1.05, 1.15, 1.00],
            "promo_prob": 0.05
        },
        "Organic Bananas 1kg": {
            "base": 110,
            "trend": 0.25,
            "weekly": [1.05, 1.08, 1.02, 0.98, 0.95, 0.94, 0.98],
            "promo_prob": 0.09
        },
        "Fresh Tomatoes 1kg": {
            "base": 70,
            "trend": -0.10,
            "weekly": [0.88, 0.90, 0.95, 1.02, 1.12, 1.18, 0.95],
            "promo_prob": 0.07
        },
        "Jasmine Rice 5kg": {
            "base": 25,
            "trend": 0.05,
            "weekly": [0.95, 0.96, 0.98, 1.00, 1.05, 1.08, 0.98],
            "promo_prob": 0.05
        },
        "Cooking Oil 1L": {
            "base": 35,
            "trend": 0.00,
            "weekly": [0.96, 0.98, 0.99, 1.00, 1.02, 1.05, 1.00],
            "promo_prob": 0.06
        },
        "Greek Yogurt 500g": {
            "base": 65,
            "trend": 0.20,
            "weekly": [1.08, 1.05, 1.02, 0.98, 0.95, 0.94, 0.98],
            "promo_prob": 0.08
        },
        "Fresh Chicken Breast": {
            "base": 45,
            "trend": -0.15,
            "weekly": [0.82, 0.85, 0.92, 1.05, 1.25, 1.28, 0.83],
            "promo_prob": 0.07
        },
        "Soft Drink 2L": {
            "base": 85,
            "trend": 0.10,
            "weekly": [0.80, 0.82, 0.85, 0.95, 1.25, 1.38, 0.95],
            "promo_prob": 0.10
        },
        "Laundry Detergent 1.5L": {
            "base": 20,
            "trend": -0.05,
            "weekly": [0.92, 0.94, 0.95, 0.98, 1.05, 1.16, 1.00],
            "promo_prob": 0.05
        },
        "Yellow Onions 1kg": {
            "base": 60,
            "trend": 0.05,
            "weekly": [0.92, 0.95, 0.98, 1.00, 1.05, 1.10, 1.00],
            "promo_prob": 0.06
        },
        "Russet Potatoes 2kg": {
            "base": 50,
            "trend": -0.12,
            "weekly": [0.90, 0.92, 0.96, 1.00, 1.08, 1.14, 1.00],
            "promo_prob": 0.06
        },
        "Unsalted Butter 250g": {
            "base": 40,
            "trend": 0.12,
            "weekly": [0.88, 0.90, 0.94, 1.02, 1.14, 1.20, 0.92],
            "promo_prob": 0.07
        },
        "Black Tea 100s": {
            "base": 30,
            "trend": 0.02,
            "weekly": [0.98, 1.00, 1.00, 1.00, 1.00, 1.02, 1.00],
            "promo_prob": 0.04
        }
    }
    
    dates = [datetime.strptime(start_date, "%Y-%m-%d") + timedelta(days=i) for i in range(num_days)]
    records = []
    
    for prod_name, cfg in products_config.items():
        base = cfg["base"]
        trend_total = cfg["trend"]
        weekly = cfg["weekly"]
        p_prob = cfg["promo_prob"]
        
        for t, dt in enumerate(dates):
            # 1. Linear trend factor (t goes from 0 to num_days - 1)
            trend_factor = 1.0 + trend_total * (t / (num_days - 1))
            
            # 2. Weekday seasonality (0 = Monday, 6 = Sunday)
            dow = dt.weekday()
            dow_factor = weekly[dow]
            
            # 3. Promo flag & boost
            is_promo = 1 if np.random.rand() < p_prob else 0
            promo_factor = 1.35 + 0.35 * np.random.rand() if is_promo else 1.0
            
            # 4. Multiplicative log-normal noise
            noise = np.random.lognormal(mean=0.0, sigma=0.12)
            
            # Expected sales
            sales_val = base * trend_factor * dow_factor * promo_factor * noise
            sales_count = max(1, int(round(sales_val)))
            
            records.append({
                "date": dt.strftime("%Y-%m-%d"),
                "product": prod_name,
                "sales": sales_count,
                "promo": is_promo
            })
            
    df = pd.DataFrame(records)
    
    if output_path:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        df.to_csv(output_path, index=False)
        print(f"Generated {len(df)} sales records across {len(products_config)} products saved to {output_path}")
        
    return df

if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    target_csv = os.path.join(script_dir, "simulated_sales.csv")
    generate_simulated_sales(output_path=target_csv)
