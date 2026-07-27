import pandas as pd
from datetime import datetime
from modules import database as db

CATEGORY_KEYWORDS = {
    "food": ["zomato", "swiggy", "restaurant", "cafe", "grocery", "food", "dinner", "lunch"],
    "transport": ["uber", "ola", "petrol", "fuel", "metro", "bus", "taxi", "cab"],
    "shopping": ["amazon", "flipkart", "myntra", "mall", "shopping", "clothes"],
    "bills": ["electricity", "water bill", "recharge", "wifi", "internet", "rent", "emi"],
    "entertainment": ["movie", "netflix", "spotify", "prime", "game", "concert"],
    "health": ["medicine", "hospital", "doctor", "pharmacy", "gym"],
    "education": ["course", "book", "tuition", "fees", "udemy"],
    "other": [],
}
def auto_categorize(description: str) -> str:
    """Guess a transaction category from its description text."""
    text = (description or "").lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        for kw in keywords:
            if kw in text:
                return category
    return "other"
def log_transaction(description, amount, ttype, category=None, date=None):
    """Add a new transaction, auto-categorizing it if no category is given."""
    date = date or datetime.now().strftime("%Y-%m-%d")
    category = category or auto_categorize(description)
    db.add_transaction(date, category, description, amount, ttype)
    return category
def get_transactions_df() -> pd.DataFrame:
    data = db.get_all_transactions()
    if not data:
        return pd.DataFrame(columns=["id", "date", "category", "description", "amount", "type"])
    df = pd.DataFrame(data)
    df["date"] = pd.to_datetime(df["date"])
    return df
def monthly_summary(df: pd.DataFrame = None) -> pd.DataFrame:
    """Return total income vs expense grouped by month."""
    if df is None:
        df = get_transactions_df()
    if df.empty:
        return pd.DataFrame(columns=["month", "income", "expense", "net_savings"])

    df["month"] = df["date"].dt.to_period("M").astype(str)
    pivot = df.pivot_table(index="month", columns="type", values="amount", aggfunc="sum", fill_value=0)
    pivot = pivot.reindex(columns=["income", "expense"], fill_value=0)
    pivot["net_savings"] = pivot["income"] - pivot["expense"]
    return pivot.reset_index()
def category_breakdown(df: pd.DataFrame = None, month: str = None) -> pd.DataFrame:
    """Return expense totals grouped by category, optionally filtered by month (YYYY-MM)."""
    if df is None:
        df = get_transactions_df()
    if df.empty:
        return pd.DataFrame(columns=["category", "amount"])

    expenses = df[df["type"] == "expense"].copy()
    if month:
        expenses = expenses[expenses["date"].dt.to_period("M").astype(str) == month]

    result = expenses.groupby("category")["amount"].sum().reset_index().sort_values("amount", ascending=False)
    return result
