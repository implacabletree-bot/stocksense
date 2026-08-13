import os
import pandas as pd
from model.lstm_forecaster import train_shared_lstm
from data.simulate import generate_simulated_sales

def test_lstm_training_reduces_loss(tmp_path):
    # Generate small simulated dataset for fast test
    df = generate_simulated_sales(num_days=180, seed=123)
    
    model_dir = os.path.join(tmp_path, "saved_model")
    model, scaler, history = train_shared_lstm(
        df,
        seq_len=14,
        epochs=8,
        batch_size=32,
        lr=0.01,
        val_days=30,
        model_dir=model_dir
    )
    
    train_losses = history["train_loss"]
    assert len(train_losses) > 1
    # Check initial vs final loss reduction
    assert train_losses[-1] < train_losses[0], f"Loss did not decrease: initial {train_losses[0]}, final {train_losses[-1]}"
    assert os.path.exists(os.path.join(model_dir, "lstm_weights.pt"))
    assert os.path.exists(os.path.join(model_dir, "scaler.json"))
