import os
import sys

# Add backend directory to sys.path
backend_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, backend_dir)

from app.state import AppStateManager

def main():
    print("Initializing AppStateManager and running shared PyTorch LSTM training...")
    mgr = AppStateManager(base_dir=backend_dir)
    res = mgr.train_and_evaluate()
    
    overall = res["overall"]
    print("\n================ WALK-FORWARD BACKTEST RESULTS ================")
    print(f"Overall Shared LSTM MAE : {overall['mae_lstm']}")
    print(f"Overall Naive (t-7) MAE : {overall['mae_naive']}")
    print(f"Overall Shared LSTM RMSE: {overall['rmse_lstm']}")
    print(f"Overall Naive (t-7) RMSE: {overall['rmse_naive']}")
    print(f"Overall Shared LSTM MAPE: {overall['mape_lstm']}%")
    print(f"Overall Naive (t-7) MAPE: {overall['mape_naive']}%")
    print(f"MAEA Accuracy Improvement over Naive: {overall['improvement_pct']}%")
    print("=================================================================\n")
    
    print("Per-Product Improvement Breakdown:")
    for prod, m in res["by_product"].items():
        print(f"  - {prod:<22}: LSTM MAE = {m['mae_lstm']:<5} | Naive MAE = {m['mae_naive']:<5} | Imprv = {m['improvement_pct']:>5.1f}%")

if __name__ == "__main__":
    main()
