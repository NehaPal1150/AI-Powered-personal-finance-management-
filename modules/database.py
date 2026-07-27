import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "finance.db")


def get_connection():
    """Return a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create all required tables if they do not already exist."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            amount REAL NOT NULL,
            type TEXT NOT NULL CHECK(type IN ('income', 'expense'))
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL UNIQUE,
            monthly_limit REAL NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS savings_goals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            goal_name TEXT NOT NULL,
            target_amount REAL NOT NULL,
            saved_amount REAL NOT NULL DEFAULT 0,
            deadline TEXT
        )
    """)
    conn.commit()
    conn.close()
def add_transaction(date, category, description, amount, ttype):
    conn = get_connection()
    conn.execute(
        "INSERT INTO transactions (date, category, description, amount, type) VALUES (?, ?, ?, ?, ?)",
        (date, category, description, amount, ttype),
    )
    conn.commit()
    conn.close()    
def get_all_transactions():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM transactions ORDER BY date").fetchall()
    conn.close()
    return [dict(r) for r in rows]
def set_budget(category, monthly_limit):
    conn = get_connection()
    conn.execute(
        """INSERT INTO budgets (category, monthly_limit) VALUES (?, ?)
           ON CONFLICT(category) DO UPDATE SET monthly_limit = excluded.monthly_limit""",
        (category, monthly_limit),
    )
    conn.commit()
    conn.close()
def get_budgets():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM budgets").fetchall()
    conn.close()
    return [dict(r) for r in rows]
def add_savings_goal(goal_name, target_amount, deadline=None):
    conn = get_connection()
    conn.execute(
        "INSERT INTO savings_goals (goal_name, target_amount, saved_amount, deadline) VALUES (?, ?, 0, ?)",
        (goal_name, target_amount, deadline),
    )
    conn.commit()
    conn.close()


def update_savings_progress(goal_id, amount_to_add):
    conn = get_connection()
    conn.execute(
        "UPDATE savings_goals SET saved_amount = saved_amount + ? WHERE id = ?",
        (amount_to_add, goal_id),
    )
    conn.commit()
    conn.close()


def get_savings_goals():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM savings_goals").fetchall()
    conn.close()
    return [dict(r) for r in rows]
def seed_sample_data_if_empty():
    """Load sample_transactions.csv into the DB the first time the app runs."""
    import csv

    conn = get_connection()
    count = conn.execute("SELECT COUNT(*) as c FROM transactions").fetchone()["c"]
    conn.close()

    if count > 0:
        return

    csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "sample_transactions.csv")
    if not os.path.exists(csv_path):
        return

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            add_transaction(
                row["date"], row["category"], row["description"],
                float(row["amount"]), row["type"]
            )        