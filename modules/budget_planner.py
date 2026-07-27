import pandas as pd
from modules import database as db
from modules.expense_tracker import get_transactions_df, category_breakdown
def set_category_budget(category: str, monthly_limit: float):
    db.set_budget(category.lower(), monthly_limit)
def get_budget_status(month: str = None) -> pd.DataFrame:
    """
    Compare current-month spending against budgets set for each category.
    Returns a DataFrame with columns: category, budget, spent, remaining, status
    """
    budgets = db.get_budgets()
    if not budgets:
        return pd.DataFrame(columns=["category", "budget", "spent", "remaining", "status"])

    df = get_transactions_df()
    if month is None and not df.empty:
        month = df["date"].dt.to_period("M").astype(str).max()

    spend_df = category_breakdown(df, month=month)
    spend_map = dict(zip(spend_df["category"], spend_df["amount"])) if not spend_df.empty else {}

    rows = []
    for b in budgets:
        cat = b["category"]
        limit = b["monthly_limit"]
        spent = spend_map.get(cat, 0)
        remaining = limit - spent
        if spent > limit:
            status = "⚠ Over Budget"
        elif spent > 0.85 * limit:
            status = "⚡ Near Limit"
        else:
            status = "✅ On Track"
        rows.append({
            "category": cat,
            "budget": limit,
            "spent": spent,
            "remaining": remaining,
            "status": status,
        })

    return pd.DataFrame(rows)
def suggest_budget_adjustments(month: str = None) -> list:
    """
    Simple AI-style rule engine: suggests budget changes based on
    historical average spending per category.
    """
    df = get_transactions_df()
    suggestions = []
    if df.empty:
        return suggestions

    expenses = df[df["type"] == "expense"].copy()
    expenses["month"] = expenses["date"].dt.to_period("M").astype(str)
    avg_by_cat = expenses.groupby("category")["amount"].mean()

    budgets = {b["category"]: b["monthly_limit"] for b in db.get_budgets()}

    for cat, avg_spend in avg_by_cat.items():
        limit = budgets.get(cat)
        if limit is None:
            suggestions.append(f"No budget set for '{cat}'. Consider setting one around ₹{avg_spend:.0f}.")
        elif avg_spend > limit:
            suggestions.append(
                f"Your average spend on '{cat}' (₹{avg_spend:.0f}) exceeds your budget (₹{limit:.0f}). "
                f"Consider raising the budget or cutting spend by ₹{avg_spend - limit:.0f}."
            )
    return suggestions
    