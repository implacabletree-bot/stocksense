import numpy as np
import pandas as pd
from model.lstm_forecaster import ProductScaler

def test_scaler_transform_and_inverse():
    df = pd.DataFrame([
        {"product": "Milk", "sales": 100},
        {"product": "Milk", "sales": 120},
        {"product": "Milk", "sales": 80},
        {"product": "Milk", "sales": 110},
        {"product": "Bread", "sales": 40},
        {"product": "Bread", "sales": 50},
    ])
    
    scaler = ProductScaler()
    scaler.fit(df)
    
    # Test Milk
    orig_val = 115.0
    scaled = scaler.transform(orig_val, "Milk")
    inv = scaler.inverse_transform(scaled, "Milk")
    
    assert np.isclose(orig_val, inv, atol=1e-3), f"Expected {orig_val}, got {inv}"

def test_scaler_unknown_product():
    scaler = ProductScaler()
    scaler.fit(pd.DataFrame([{"product": "Milk", "sales": 100}]))
    
    # Scaling unknown product fallback to mean 0, std 1
    val = 50.0
    scaled = scaler.transform(val, "Unknown")
    inv = scaler.inverse_transform(scaled, "Unknown")
    assert np.isclose(val, inv, atol=1e-3)
