import os
import re
from datetime import datetime

from modules.expense_tracker import get_transactions_df, category_breakdown, monthly_summary
from modules.budget_planner import get_budget_status, suggest_budget_adjustments
from modules.savings_goals import get_goals_df, savings_recommendations
from modules.predictive_analytics import forecast_spending, detect_spending_trend
def _current_month():
    df = get_transactions_df()
    if df.empty:
        return datetime.now().strftime("%Y-%m")
    return df["date"].dt.to_period("M").astype(str).max()
def _handle_category_spend(user_msg: str) -> str:
    df = get_transactions_df()
    if df.empty:
        return "You don't have any transactions logged yet. Add some to get insights!"

    month = _current_month()
    breakdown = category_breakdown(df, month=month)
    if breakdown.empty:
        return f"No expenses found for {month} yet."

    for _, row in breakdown.iterrows():
        if row["category"] in user_msg.lower():
            return f"You've spent ₹{row['amount']:.0f} on {row['category']} in {month}."

    top = breakdown.iloc[0]
    lines = [f"Here's your expense breakdown for {month}:"]
    for _, row in breakdown.iterrows():
        lines.append(f"  • {row['category'].title()}: ₹{row['amount']:.0f}")
    lines.append(f"\nYour biggest expense category is {top['category']} at ₹{top['amount']:.0f}.")
    return "\n".join(lines)
def _handle_budget_status() -> str:
    status = get_budget_status()
    if status.empty:
        return "You haven't set any budgets yet. Head to the Budget Planner tab to set one!"
    lines = ["Here's your current budget status:"]
    for _, row in status.iterrows():
        lines.append(f"  • {row['category'].title()}: ₹{row['spent']:.0f} / ₹{row['budget']:.0f} — {row['status']}")
    return "\n".join(lines)
def _handle_savings() -> str:
    recs = savings_recommendations()
    if not recs:
        return "You don't have any savings goals yet. Add one in the Savings Goals tab!"
    return "\n".join(recs)
def _handle_forecast(user_msg: str) -> str:
    months_ahead = 3
    match = re.search(r"(\d+)\s*month", user_msg.lower())
    if match:
        months_ahead = int(match.group(1))

    result = forecast_spending(months_ahead=months_ahead)
    if result["message"]:
        return result["message"]

    trend = detect_spending_trend()
    lines = [f"Based on your history, here's your spending forecast:"]
    for _, row in result["forecast"].iterrows():
        lines.append(f"  • {row['month']}: ~₹{row['predicted_amount']:.0f}")
    lines.append(f"\n{trend}")
    if result["mae"] is not None:
        lines.append(f"(model's average prediction error: ±₹{result['mae']:.0f})")
    return "\n".join(lines)
def _handle_summary() -> str:
    summary = monthly_summary()
    if summary.empty:
        return "No transaction history yet — start logging your income and expenses!"
    latest = summary.iloc[-1]
    return (
        f"For {latest['month']}: Income ₹{latest['income']:.0f}, "
        f"Expenses ₹{latest['expense']:.0f}, Net Savings ₹{latest['net_savings']:.0f}."
    )
def _handle_advice() -> str:
    tips = suggest_budget_adjustments()
    trend = detect_spending_trend()
    advice = ["💡 Personalized advice:"]
    if tips:
        advice.extend([f"  • {t}" for t in tips])
    advice.append(f"  • {trend}")
    advice.append("  • Try to save at least 20% of your income each month (the 50/30/20 rule).")
    return "\n".join(advice)
INTENTS = [
    (r"\b(budget|over budget|budget status)\b", _handle_budget_status),
    (r"\b(save|saving|savings|goal)\b", _handle_savings),
    (r"\b(forecast|predict|future|next month)\b", _handle_forecast),
    (r"\b(summary|overview|how am i doing)\b", _handle_summary),
    (r"\b(advice|tip|suggest|recommend)\b", _handle_advice),
    (r"\b(spend|spent|expense|expenditure)\b", _handle_category_spend),
]


def get_bot_response(user_msg: str) -> str:
    """Route the user's message to the right handler using simple intent matching."""
    if not user_msg or not user_msg.strip():
        return "Ask me things like: 'How much did I spend on food?', 'Am I over budget?', or 'Forecast my spending for next 3 months'."

    msg_lower = user_msg.lower()
    for pattern, handler in INTENTS:
        if re.search(pattern, msg_lower):
            if handler in (_handle_category_spend, _handle_forecast):
                return handler(user_msg)
            return handler()

    return ("I can help with expense breakdowns, budget status, savings goals, and spending forecasts. "
            "Try asking: 'What's my budget status?' or 'Forecast my spending'.")