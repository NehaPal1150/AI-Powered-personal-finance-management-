import pandas as pd
from datetime import datetime
from modules import database as db
def create_goal(goal_name: str, target_amount: float, deadline: str = None):
    db.add_savings_goal(goal_name, target_amount, deadline)
def add_contribution(goal_id: int, amount: float):
    db.update_savings_progress(goal_id, amount)
def get_goals_df() -> pd.DataFrame:
    goals = db.get_savings_goals()
    if not goals:
        return pd.DataFrame(columns=["id", "goal_name", "target_amount", "saved_amount", "deadline", "progress_pct"])
    df = pd.DataFrame(goals)
    df["progress_pct"] = (df["saved_amount"] / df["target_amount"] * 100).round(1)
    return df
def monthly_target_for_goal(goal: dict) -> float:
    """Estimate how much must be saved per month to reach the goal by its deadline."""
    remaining = goal["target_amount"] - goal["saved_amount"]
    if remaining <= 0:
        return 0.0
    if not goal.get("deadline"):
        return remaining

    try:
        deadline_date = datetime.strptime(goal["deadline"], "%Y-%m-%d")
    except ValueError:
        return remaining

    months_left = max(1, (deadline_date.year - datetime.now().year) * 12 +
                       (deadline_date.month - datetime.now().month))
    return round(remaining / months_left, 2)
def savings_recommendations() -> list:
    """Generate simple recommendations for every active goal."""
    goals = db.get_savings_goals()
    recs = []
    for g in goals:
        remaining = g["target_amount"] - g["saved_amount"]
        if remaining <= 0:
            recs.append(f"🎉 Goal '{g['goal_name']}' is already achieved!")
            continue
        monthly_needed = monthly_target_for_goal(g)
        recs.append(
            f"To reach '{g['goal_name']}' (₹{g['target_amount']:.0f}), save about "
            f"₹{monthly_needed:.0f}/month."
        )
    return recs        