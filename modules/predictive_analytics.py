import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

from modules.expense_tracker import get_transactions_df
def _monthly_expense_series(df: pd.DataFrame = None, category: str = None) -> pd.DataFrame:
    if df is None:
        df = get_transactions_df()
    if df.empty:
        return pd.DataFrame(columns=["month", "amount"])

    expenses = df[df["type"] == "expense"].copy()
    if category:
        expenses = expenses[expenses["category"] == category]

    expenses["month"] = expenses["date"].dt.to_period("M")
    monthly = expenses.groupby("month")["amount"].sum().reset_index()
    monthly = monthly.sort_values("month")
    return monthly
def forecast_spending(months_ahead: int = 3, category: str = None, model_type: str = "linear"):
    """
    Forecast total (or category-specific) spending for the next `months_ahead` months.

    Returns:
        dict with keys: history (DataFrame), forecast (DataFrame), mae (float or None)
    """
    monthly = _monthly_expense_series(category=category)

    if len(monthly) < 2:
        return {
            "history": monthly,
            "forecast": pd.DataFrame(columns=["month", "predicted_amount"]),
            "mae": None,
            "message": "Not enough historical data yet. Add more transactions across at least 2-3 months "
                       "for accurate predictions.",
        }
    X = np.arange(len(monthly)).reshape(-1, 1)
    y = monthly["amount"].values

    if model_type == "random_forest" and len(monthly) >= 6:
        model = RandomForestRegressor(n_estimators=200, random_state=42)
    else:
        model = LinearRegression()

    model.fit(X, y)

    preds_in_sample = model.predict(X)
    mae = mean_absolute_error(y, preds_in_sample)

    future_X = np.arange(len(monthly), len(monthly) + months_ahead).reshape(-1, 1)
    future_preds = model.predict(future_X)
    future_preds = np.clip(future_preds, a_min=0, a_max=None)

    last_period = monthly["month"].iloc[-1]
    future_months = [str(last_period + i) for i in range(1, months_ahead + 1)]

    forecast_df = pd.DataFrame({
        "month": future_months,
        "predicted_amount": future_preds.round(2),
    })

    monthly_out = monthly.copy()
    monthly_out["month"] = monthly_out["month"].astype(str)

    return {
        "history": monthly_out,
        "forecast": forecast_df,
        "mae": round(mae, 2),
        "message": None,
    }
def detect_spending_trend(category: str = None) -> str:
    """Return a plain-English description of whether spending is trending up or down."""
    monthly = _monthly_expense_series(category=category)
    if len(monthly) < 2:
        return "Not enough data to detect a trend yet."

    y = monthly["amount"].values
    X = np.arange(len(y)).reshape(-1, 1)
    model = LinearRegression().fit(X, y)
    slope = model.coef_[0]

    if slope > 50:
        return f"📈 Spending is trending upward (~₹{slope:.0f} increase per month)."
    elif slope < -50:
        return f"📉 Spending is trending downward (~₹{abs(slope):.0f} decrease per month)."
    else:
        return "➡ Spending has been relatively stable month to month."