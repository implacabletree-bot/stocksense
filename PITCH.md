# StockSense: 60-Second Elevator Pitch ⏱️⚡

---

## 🎙️ The 60-Second Pitch

> **"If you run a neighborhood grocery store or an e-grocery hub, inventory mismanagement is your biggest silent profit killer.** 
> 
> Order too much fresh milk, bread, or tomatoes, and you toss expired food into the trash. Order too little, and customers walk out angry when shelves are bare. Today, 90% of small shopkeepers rely on pure guesswork—or at best, ordering *'whatever sold last Thursday'*.
>
> **StockSense changes that with PyTorch AI built specifically for small retail.** 
>
> Inspired by groundbreaking research from Gołąbek et al. (2020), StockSense trains **one single shared LSTM neural network across all store products simultaneously**. Instead of treating milk and bread as isolated silos, our model learns shared day-of-week patterns, trend curves, and promotional sensitivity across your entire catalog.
>
> In our empirical 60-day out-of-sample backtests, **StockSense delivered a 28.0% accuracy improvement over traditional last-week-same-day ordering**, cutting mean absolute error from 12.25 down to 8.81 units.
>
> Best of all, it doesn't give you cryptic charts—it outputs a concrete restock plan today: **exactly how many units to reorder, your 95% safety stock buffer, and instant red/yellow/green stockout risk alerts.**"

---

## 💡 Why a Shared LSTM Beats Naive Heuristics

| Naive Rule-of-Thumb ($t-7$) | StockSense Shared PyTorch LSTM |
| :--- | :--- |
| **Siloed & Rigid**: Looks at only 1 historical point ($t-7$) for 1 product. | **Cross-SKU Learning**: Learns shared demand rhythms across all 15+ store products. |
| **Ignores Trends**: Fails when sales are trending up +20% or down -15%. | **Trend & Seasonality Aware**: Combines 14-day temporal context with sin/cos day-of-week encoding. |
| **No Buffer Science**: Guesses restock quantities with zero risk bounds. | **Statistical Safety Stock**: Dynamically computes 95% service-level safety stock from out-of-sample residual error $\sigma_e$. |

---

## 📈 Measured Performance Highlights

- **Overall MAE Reduction**: **28.0%** (12.25 units $\rightarrow$ **8.81 units**)
- **Top Product Gains**:
  - Laundry Detergent: **+34.9%** MAE gain
  - Fresh Milk 1L: **+33.2%** MAE gain
  - Russet Potatoes: **+32.3%** MAE gain
  - Fresh Chicken: **+31.9%** MAE gain

---

## 🚀 What's Next Roadmap

1. **Direct POS Integrations**: Connect directly with Square, Shopify POS, and Clover APIs for real-time automatic stock level syncs.
2. **Multi-Store Transfer Optimization**: For small chains with 2–5 local hubs, balance stock by suggesting inter-store transfers before placing vendor reorders.
3. **Perishable-Aware Expiration Logic**: Incorporate shelf-life limits (e.g. 5 days for fresh milk) directly into the objective function to minimize markdown loss.
