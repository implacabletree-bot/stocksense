import os
import json
import sqlite3
import pandas as pd
from datetime import datetime
from model.lstm_forecaster import (
    train_shared_lstm,
    load_model_and_scaler,
    forecast_7days_autoregressive
)
from model.backtest import run_walk_forward_backtest
from stock_planner import calculate_stock_plan

class AppStateManager:
    def __init__(self, base_dir: str):
        self.base_dir = base_dir
        self.data_dir = os.path.join(base_dir, "data")
        self.model_dir = os.path.join(base_dir, "saved_model")
        self.db_path = os.path.join(base_dir, "stocksense.db")
        self.active_csv_path = os.path.join(self.data_dir, "simulated_sales.csv")

        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(self.model_dir, exist_ok=True)
        self._init_db()

        self.model = None
        self.scaler = None
        self.backtest_results = None
        self.last_trained_at = None

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stock_levels (
                product TEXT PRIMARY KEY,
                current_stock REAL NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        conn.commit()
        conn.close()

    def get_stock(self, product: str, default_stock: float = 100.0) -> float:
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT current_stock FROM stock_levels WHERE product = ?", (product,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return float(row[0])
        return default_stock

    def set_stock(self, product: str, current_stock: float):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        now_str = datetime.now().isoformat()
        cursor.execute("""
            INSERT INTO stock_levels (product, current_stock, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(product) DO UPDATE SET
                current_stock = excluded.current_stock,
                updated_at = excluded.updated_at
        """, (product, current_stock, now_str))
        conn.commit()
        conn.close()

    def load_active_df(self) -> pd.DataFrame:
        if not os.path.exists(self.active_csv_path):
            from data.simulate import generate_simulated_sales
            generate_simulated_sales(output_path=self.active_csv_path)
        df = pd.read_csv(self.active_csv_path)
        df["date"] = pd.to_datetime(df["date"])
        return df

    def initialize_system(self, force_retrain=False):
        df = self.load_active_df()

        # Seed initial realistic stock levels for 15 products if DB empty
        unique_prods = df["product"].unique()
        for prod in unique_prods:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT current_stock FROM stock_levels WHERE product = ?", (prod,))
            if not cursor.fetchone():
                # Get last 7 days average sales to pick realistic stock level (e.g. 2-5 days worth)
                prod_recent = df[df["product"] == prod].tail(14)
                avg_sales = float(prod_recent["sales"].mean()) if len(prod_recent) > 0 else 50.0
                # Assign varied initial stock levels to demonstrate LOW, MEDIUM, and HIGH risks
                if "Milk" in prod or "Soft Drink" in prod:
                    init_stock = round(avg_sales * 1.5, 0) # HIGH risk (<3 days)
                elif "Tomatoes" in prod or "Chicken" in prod:
                    init_stock = round(avg_sales * 4.0, 0) # MEDIUM risk (3-7 days)
                else:
                    init_stock = round(avg_sales * 9.0, 0) # LOW risk (>7 days)
                self.set_stock(prod, init_stock)
            conn.close()

        # Try loading existing model
        if not force_retrain:
            self.model, self.scaler = load_model_and_scaler(self.model_dir)

        if self.model is None or self.scaler is None or force_retrain:
            self.train_and_evaluate()
        else:
            # Run quick backtest load or calculation
            backtest_cache_path = os.path.join(self.model_dir, "backtest_results.json")
            if os.path.exists(backtest_cache_path):
                with open(backtest_cache_path, "r") as f:
                    cached = json.load(f)
                    self.backtest_results = cached.get("metrics")
                    self.last_trained_at = cached.get("trained_at")
            if self.backtest_results is None:
                self.backtest_results = run_walk_forward_backtest(
                    self.model, self.scaler, df, seq_len=14, backtest_days=60
                )
                self.last_trained_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def train_and_evaluate(self):
        df = self.load_active_df()
        model, scaler, history = train_shared_lstm(
            df,
            seq_len=14,
            epochs=35,
            batch_size=64,
            lr=0.003,
            val_days=60,
            model_dir=self.model_dir
        )
        self.model = model
        self.scaler = scaler
        
        backtest_res = run_walk_forward_backtest(
            model, scaler, df, seq_len=14, backtest_days=60
        )
        self.backtest_results = backtest_res
        self.last_trained_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Cache backtest results to disk
        cache_data = {
            "trained_at": self.last_trained_at,
            "metrics": backtest_res
        }
        with open(os.path.join(self.model_dir, "backtest_results.json"), "w") as f:
            json.dump(cache_data, f)

        return backtest_res
