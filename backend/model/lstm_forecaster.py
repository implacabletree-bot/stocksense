import os
import json
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader

class ProductScaler:
    """Computes and applies log1p + standard scaling per product."""
    def __init__(self):
        self.stats = {} # prod -> {"mean": float, "std": float}

    def fit(self, df: pd.DataFrame):
        self.stats = {}
        for prod, group in df.groupby("product"):
            log_sales = np.log1p(group["sales"].values.astype(np.float32))
            mean = float(np.mean(log_sales))
            std = float(np.std(log_sales))
            if std < 1e-6:
                std = 1.0
            self.stats[prod] = {"mean": mean, "std": std}

    def transform(self, sales: float, product: str) -> float:
        log_s = np.log1p(float(sales))
        stat = self.stats.get(product, {"mean": 0.0, "std": 1.0})
        return (log_s - stat["mean"]) / stat["std"]

    def inverse_transform(self, scaled_val: float, product: str) -> float:
        stat = self.stats.get(product, {"mean": 0.0, "std": 1.0})
        log_s = scaled_val * stat["std"] + stat["mean"]
        sales = np.expm1(log_s)
        return float(np.maximum(0.0, sales))

    def to_dict(self):
        return self.stats

    def from_dict(self, d: dict):
        self.stats = d


class SharedLSTMModel(nn.Module):
    """
    Shared LSTM neural network trained across all products.
    Inputs per timestep: [scaled_log_sales, sin_dow, cos_dow, promo]
    """
    def __init__(self, input_size=4, hidden_size=64, num_layers=2, dropout=0.1):
        super().__init__()
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0.0
        )
        self.fc = nn.Sequential(
            nn.Linear(hidden_size, 32),
            nn.ReLU(),
            nn.Linear(32, 1)
        )

    def forward(self, x):
        # x: (batch_size, seq_len, input_size)
        out, _ = self.lstm(x)
        last_step = out[:, -1, :]
        return self.fc(last_step).squeeze(-1)


class SalesSequenceDataset(Dataset):
    def __init__(self, X: np.ndarray, y: np.ndarray):
        self.X = torch.tensor(X, dtype=torch.float32)
        self.y = torch.tensor(y, dtype=torch.float32)

    def __len__(self):
        return len(self.X)

    def __getitem__(self, idx):
        return self.X[idx], self.y[idx]


def prepare_product_features(df: pd.DataFrame, scaler: ProductScaler):
    """Adds sin_dow, cos_dow, and scaled_sales to dataframe."""
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values(["product", "date"]).reset_index(drop=True)
    
    dows = df["date"].dt.dayofweek.values
    df["sin_dow"] = np.sin(2 * np.pi * dows / 7.0)
    df["cos_dow"] = np.cos(2 * np.pi * dows / 7.0)
    
    if "promo" not in df.columns:
        df["promo"] = 0
    df["promo"] = df["promo"].astype(np.float32)

    scaled_sales = []
    for idx, row in df.iterrows():
        scaled_sales.append(scaler.transform(row["sales"], row["product"]))
    df["scaled_sales"] = scaled_sales

    return df


def create_sequences(df: pd.DataFrame, seq_len=14, val_days=60):
    """
    Creates sequences across all products.
    Splits into train sequences and val sequences based on cutoff date.
    """
    train_X, train_y = [], []
    val_X, val_y = [], []

    for prod, group in df.groupby("product"):
        group = group.sort_values("date").reset_index(drop=True)
        feats = group[["scaled_sales", "sin_dow", "cos_dow", "promo"]].values
        n = len(feats)
        val_start_idx = n - val_days

        for i in range(n - seq_len):
            x_seq = feats[i : i + seq_len]
            y_target = feats[i + seq_len, 0] # predict scaled sales of next day
            
            target_idx = i + seq_len
            if target_idx < val_start_idx:
                train_X.append(x_seq)
                train_y.append(y_target)
            else:
                val_X.append(x_seq)
                val_y.append(y_target)

    return (
        np.array(train_X, dtype=np.float32),
        np.array(train_y, dtype=np.float32),
        np.array(val_X, dtype=np.float32),
        np.array(val_y, dtype=np.float32),
    )


def train_shared_lstm(
    df: pd.DataFrame,
    seq_len=14,
    epochs=50,
    batch_size=64,
    lr=0.003,
    val_days=60,
    model_dir="saved_model"
):
    scaler = ProductScaler()
    # Fit scaler on training split only (up to val_days from end)
    max_date = pd.to_datetime(df["date"]).max()
    cutoff_date = max_date - pd.Timedelta(days=val_days)
    train_df_raw = df[pd.to_datetime(df["date"]) < cutoff_date]
    if len(train_df_raw) == 0:
        train_df_raw = df # fallback
    scaler.fit(train_df_raw)

    feat_df = prepare_product_features(df, scaler)
    train_X, train_y, val_X, val_y = create_sequences(feat_df, seq_len=seq_len, val_days=val_days)

    train_dataset = SalesSequenceDataset(train_X, train_y)
    val_dataset = SalesSequenceDataset(val_X, val_y)

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)

    model = SharedLSTMModel(input_size=4, hidden_size=64, num_layers=2, dropout=0.1)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)
    criterion = nn.MSELoss()

    best_val_loss = float("inf")
    patience = 12
    patience_counter = 0
    best_weights = None

    history = {"train_loss": [], "val_loss": []}

    for epoch in range(epochs):
        model.train()
        running_train_loss = 0.0
        for bx, by in train_loader:
            optimizer.zero_grad()
            preds = model(bx)
            loss = criterion(preds, by)
            loss.backward()
            optimizer.step()
            running_train_loss += loss.item() * len(bx)
        
        train_loss = running_train_loss / len(train_dataset)

        model.eval()
        running_val_loss = 0.0
        with torch.no_grad():
            for bx, by in val_loader:
                preds = model(bx)
                loss = criterion(preds, by)
                running_val_loss += loss.item() * len(bx)
        val_loss = running_val_loss / len(val_dataset)

        history["train_loss"].append(train_loss)
        history["val_loss"].append(val_loss)

        if val_loss < best_val_loss:
            best_val_loss = val_loss
            patience_counter = 0
            best_weights = model.state_dict()
        else:
            patience_counter += 1
            if patience_counter >= patience:
                break

    if best_weights is not None:
        model.load_state_dict(best_weights)

    os.makedirs(model_dir, exist_ok=True)
    torch.save(model.state_dict(), os.path.join(model_dir, "lstm_weights.pt"))
    with open(os.path.join(model_dir, "scaler.json"), "w") as f:
        json.dump(scaler.to_dict(), f)

    return model, scaler, history


def load_model_and_scaler(model_dir="saved_model"):
    weights_path = os.path.join(model_dir, "lstm_weights.pt")
    scaler_path = os.path.join(model_dir, "scaler.json")
    if not os.path.exists(weights_path) or not os.path.exists(scaler_path):
        return None, None

    model = SharedLSTMModel(input_size=4, hidden_size=64, num_layers=2, dropout=0.1)
    model.load_state_dict(torch.load(weights_path, map_location=torch.device('cpu')))
    model.eval()

    scaler = ProductScaler()
    with open(scaler_path, "r") as f:
        scaler.from_dict(json.load(f))

    return model, scaler


def forecast_7days_autoregressive(
    model: SharedLSTMModel,
    scaler: ProductScaler,
    prod_df: pd.DataFrame,
    seq_len=14
) -> list:
    """
    Autoregressively predicts next 7 days sales for a single product.
    Returns list of dicts: [{"date": YYYY-MM-DD, "sales": float}, ...]
    """
    model.eval()
    prod_df = prod_df.sort_values("date").reset_index(drop=True)
    last_14 = prod_df.tail(seq_len).copy()
    
    prod_name = last_14["product"].iloc[0]
    last_date = pd.to_datetime(last_14["date"].iloc[-1])

    # Build sequence array shape (1, seq_len, 4)
    feat_df = prepare_product_features(last_14, scaler)
    seq = feat_df[["scaled_sales", "sin_dow", "cos_dow", "promo"]].values.copy()

    forecasts = []

    for day_i in range(1, 8):
        next_date = last_date + pd.Timedelta(days=day_i)
        dow = next_date.weekday()
        sin_dow = float(np.sin(2 * np.pi * dow / 7.0))
        cos_dow = float(np.cos(2 * np.pi * dow / 7.0))
        promo = 0.0 # future promo assumed 0 unless specified

        seq_tensor = torch.tensor(seq[np.newaxis, :, :], dtype=torch.float32)
        with torch.no_grad():
            pred_scaled = float(model(seq_tensor).item())

        pred_sales = scaler.inverse_transform(pred_scaled, prod_name)
        forecasts.append({
            "date": next_date.strftime("%Y-%m-%d"),
            "sales": float(round(pred_sales, 1))
        })

        # Slide sequence window
        next_feat = np.array([pred_scaled, sin_dow, cos_dow, promo], dtype=np.float32)
        seq = np.vstack([seq[1:], next_feat])

    return forecasts
