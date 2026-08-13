import numpy as np
import pandas as pd
import torch
from model.lstm_forecaster import (
    SharedLSTMModel,
    ProductScaler,
    prepare_product_features
)

def run_walk_forward_backtest(
    model: SharedLSTMModel,
    scaler: ProductScaler,
    df: pd.DataFrame,
    seq_len=14,
    backtest_days=60
) -> dict:
    """
    Evaluates the shared LSTM model against Naive (same weekday, last week)
    on the last backtest_days for every product.
    
    Returns structured results per product + aggregate stats.
    """
    model.eval()
    feat_df = prepare_product_features(df, scaler)

    product_results = {}
    all_actuals = []
    all_lstm_preds = []
    all_naive_preds = []

    for prod, group in feat_df.groupby("product"):
        group = group.sort_values("date").reset_index(drop=True)
        sales_actual = group["sales"].values
        n = len(group)
        
        if n < backtest_days + seq_len + 7:
            continue

        start_idx = n - backtest_days
        actuals = []
        lstm_preds = []
        naive_preds = []

        feats = group[["scaled_sales", "sin_dow", "cos_dow", "promo"]].values

        for idx in range(start_idx, n):
            # Target actual sales at idx
            act_y = sales_actual[idx]
            
            # Naive baseline: sales at idx - 7
            naive_y = sales_actual[idx - 7]
            
            # LSTM prediction using preceding seq_len days
            x_seq = feats[idx - seq_len : idx]
            x_tensor = torch.tensor(x_seq[np.newaxis, :, :], dtype=torch.float32)
            
            with torch.no_grad():
                pred_scaled = float(model(x_tensor).item())
            
            lstm_y = scaler.inverse_transform(pred_scaled, prod)

            actuals.append(act_y)
            lstm_preds.append(lstm_y)
            naive_preds.append(naive_y)

        actuals = np.array(actuals, dtype=np.float32)
        lstm_preds = np.array(lstm_preds, dtype=np.float32)
        naive_preds = np.array(naive_preds, dtype=np.float32)

        # MAE
        mae_lstm = float(np.mean(np.abs(actuals - lstm_preds)))
        mae_naive = float(np.mean(np.abs(actuals - naive_preds)))

        # RMSE
        rmse_lstm = float(np.sqrt(np.mean((actuals - lstm_preds)**2)))
        rmse_naive = float(np.sqrt(np.mean((actuals - naive_preds)**2)))

        # MAPE
        mape_lstm = float(np.mean(np.abs(actuals - lstm_preds) / np.maximum(1.0, actuals)) * 100.0)
        mape_naive = float(np.mean(np.abs(actuals - naive_preds) / np.maximum(1.0, actuals)) * 100.0)

        # Improvement % over naive
        if mae_naive > 1e-5:
            pct_improvement = float((mae_naive - mae_lstm) / mae_naive * 100.0)
        else:
            pct_improvement = 0.0

        # Residual std dev for safety stock math
        residuals = actuals - lstm_preds
        residual_std = float(np.std(residuals))

        product_results[prod] = {
            "mae_lstm": round(mae_lstm, 2),
            "mae_naive": round(mae_naive, 2),
            "rmse_lstm": round(rmse_lstm, 2),
            "rmse_naive": round(rmse_naive, 2),
            "mape_lstm": round(mape_lstm, 2),
            "mape_naive": round(mape_naive, 2),
            "improvement_pct": round(pct_improvement, 1),
            "residual_std": round(residual_std, 2)
        }

        all_actuals.extend(actuals)
        all_lstm_preds.extend(lstm_preds)
        all_naive_preds.extend(naive_preds)

    all_actuals = np.array(all_actuals, dtype=np.float32)
    all_lstm_preds = np.array(all_lstm_preds, dtype=np.float32)
    all_naive_preds = np.array(all_naive_preds, dtype=np.float32)

    overall_mae_lstm = float(np.mean(np.abs(all_actuals - all_lstm_preds)))
    overall_mae_naive = float(np.mean(np.abs(all_actuals - all_naive_preds)))
    overall_rmse_lstm = float(np.sqrt(np.mean((all_actuals - all_lstm_preds)**2)))
    overall_rmse_naive = float(np.sqrt(np.mean((all_actuals - all_naive_preds)**2)))
    overall_mape_lstm = float(np.mean(np.abs(all_actuals - all_lstm_preds) / np.maximum(1.0, all_actuals)) * 100.0)
    overall_mape_naive = float(np.mean(np.abs(all_actuals - all_naive_preds) / np.maximum(1.0, all_actuals)) * 100.0)
    overall_improvement = float((overall_mae_naive - overall_mae_lstm) / overall_mae_naive * 100.0)

    return {
        "overall": {
            "mae_lstm": round(overall_mae_lstm, 2),
            "mae_naive": round(overall_mae_naive, 2),
            "rmse_lstm": round(overall_rmse_lstm, 2),
            "rmse_naive": round(overall_rmse_naive, 2),
            "mape_lstm": round(overall_mape_lstm, 2),
            "mape_naive": round(overall_mape_naive, 2),
            "improvement_pct": round(overall_improvement, 1)
        },
        "by_product": product_results
    }
