import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date

from modules import database as db
from modules.expense_tracker import (
    log_transaction, get_transactions_df, monthly_summary, category_breakdown
)
from modules.budget_planner import set_category_budget, get_budget_status, suggest_budget_adjustments
from modules.savings_goals import create_goal, add_contribution, get_goals_df, savings_recommendations
from modules.predictive_analytics import forecast_spending, detect_spending_trend
from modules.chatbot import get_bot_response

st.set_page_config(page_title="Project Banana — AI Finance Manager", page_icon="💰", layout="wide")

db.init_db()
db.seed_sample_data_if_empty()

st.title(" AI-Powered Personal Finance Manager")
st.caption("Automated expense tracking · Budget planning · Savings goals · Predictive analytics · AI chatbot")

tabs = st.tabs(["📊 Dashboard", "🧾 Expenses", "🎯 Budget & Goals", "🔮 Predictions", "🤖 AI Chatbot"])
with tabs[0]:
    df = get_transactions_df()

    if df.empty:
        st.info("No transactions yet. Add some in the Expenses tab!")
    else:
        summary = monthly_summary(df)
        latest = summary.iloc[-1]

        col1, col2, col3 = st.columns(3)
        col1.metric("This Month's Income", f"₹{latest['income']:.0f}")
        col2.metric("This Month's Expenses", f"₹{latest['expense']:.0f}")
        col3.metric("Net Savings", f"₹{latest['net_savings']:.0f}",
                     delta=f"{(latest['net_savings'] / latest['income'] * 100) if latest['income'] else 0:.1f}% of income")

        st.subheader("Income vs Expenses Over Time")
        fig1 = px.bar(summary, x="month", y=["income", "expense"], barmode="group",
                      labels={"value": "Amount (₹)", "month": "Month"})
        st.plotly_chart(fig1, use_container_width=True)

        st.subheader("Spending by Category (Current Month)")
        current_month = df["date"].dt.to_period("M").astype(str).max()
        breakdown = category_breakdown(df, month=current_month)
        if not breakdown.empty:
            fig2 = px.pie(breakdown, names="category", values="amount", hole=0.4)
            st.plotly_chart(fig2, use_container_width=True)
with tabs[1]:
    st.subheader("Log a New Transaction")
    with st.form("add_transaction_form", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        t_date = c1.date_input("Date", value=date.today())
        t_type = c2.selectbox("Type", ["expense", "income"])
        t_amount = c3.number_input("Amount (₹)", min_value=0.0, step=50.0)
        t_desc = st.text_input("Description (e.g., 'Zomato order', 'Salary')")
        t_category = st.selectbox(
            "Category (leave as Auto to let AI detect it)",
            ["auto", "food", "transport", "shopping", "bills", "entertainment", "health", "education", "income", "other"]
        )
        submitted = st.form_submit_button("Add Transaction")
        if submitted and t_desc and t_amount > 0:
            cat = None if t_category == "auto" else t_category
            used_category = log_transaction(t_desc, t_amount, t_type, category=cat, date=str(t_date))
            st.success(f"Added! Categorized as: **{used_category}**")

    st.subheader("Transaction History")
    df = get_transactions_df()
    if df.empty:
        st.info("No transactions logged yet.")
    else:
        st.dataframe(
            df.sort_values("date", ascending=False)[["date", "type", "category", "description", "amount"]],
            use_container_width=True, hide_index=True
        )
with tabs[2]:
    col_budget, col_goals = st.columns(2)

    with col_budget:
        st.subheader("Set a Budget")
        with st.form("budget_form", clear_on_submit=True):
            b_cat = st.selectbox("Category", ["food", "transport", "shopping", "bills", "entertainment", "health", "education", "other"])
            b_limit = st.number_input("Monthly Limit (₹)", min_value=0.0, step=500.0)
            b_submit = st.form_submit_button("Save Budget")
            if b_submit and b_limit > 0:
                set_category_budget(b_cat, b_limit)
                st.success(f"Budget set: {b_cat} → ₹{b_limit:.0f}/month")

        st.subheader("Current Budget Status")
        status_df = get_budget_status()
        if status_df.empty:
            st.info("No budgets set yet.")
        else:
            st.dataframe(status_df, use_container_width=True, hide_index=True)

        tips = suggest_budget_adjustments()
        if tips:
            st.write("**AI Suggestions:**")
            for t in tips:
                st.write(f"- {t}")
    with col_goals:
        st.subheader("Create a Savings Goal")
        with st.form("goal_form", clear_on_submit=True):
            g_name = st.text_input("Goal Name (e.g., 'New Laptop')")
            g_target = st.number_input("Target Amount (₹)", min_value=0.0, step=1000.0)
            g_deadline = st.date_input("Deadline", value=None)
            g_submit = st.form_submit_button("Create Goal")
            if g_submit and g_name and g_target > 0:
                create_goal(g_name, g_target, str(g_deadline) if g_deadline else None)
                st.success(f"Goal '{g_name}' created!")

        st.subheader("Your Savings Goals")
        goals_df = get_goals_df()
        if goals_df.empty:
            st.info("No savings goals yet.")
        else:
            for _, g in goals_df.iterrows():
                st.write(f"**{g['goal_name']}** — ₹{g['saved_amount']:.0f} / ₹{g['target_amount']:.0f}")
                st.progress(min(1.0, g["progress_pct"] / 100))
                add_amt = st.number_input(f"Add contribution to '{g['goal_name']}'", min_value=0.0, step=500.0, key=f"contrib_{g['id']}")
                if st.button(f"Contribute to {g['goal_name']}", key=f"btn_{g['id']}"):
                    if add_amt > 0:
                        add_contribution(int(g["id"]), add_amt)
                        st.rerun()

            st.write("**AI Recommendations:**")
            for r in savings_recommendations():
                st.write(f"- {r}")
with tabs[3]:
    st.subheader("🔮 Predictive Spending Analytics")
    col1, col2 = st.columns(2)
    months_ahead = col1.slider("Months to forecast", 1, 6, 3)
    model_type = col2.selectbox("Model", ["linear", "random_forest"], format_func=lambda x: "Linear Regression" if x == "linear" else "Random Forest")

    result = forecast_spending(months_ahead=months_ahead, model_type=model_type)

    if result["message"]:
        st.warning(result["message"])
    else:
        history = result["history"]
        forecast = result["forecast"]

        combined = pd.concat([
            history.rename(columns={"amount": "value"}).assign(type="Actual"),
            forecast.rename(columns={"predicted_amount": "value"}).assign(type="Forecast"),
        ])

        fig = px.line(combined, x="month", y="value", color="type", markers=True,
                      labels={"value": "Amount (₹)", "month": "Month"})
        st.plotly_chart(fig, use_container_width=True)

        st.write(f"**Model average error (MAE):** ±₹{result['mae']:.0f}")
        st.write(f"**Trend:** {detect_spending_trend()}")

        st.dataframe(forecast, use_container_width=True, hide_index=True)
with tabs[4]:
    st.subheader("🤖 Ask Your AI Finance Assistant")
    st.caption("Try: 'How much did I spend on food?', 'Am I over budget?', 'Forecast my spending for 3 months', 'Give me savings advice'")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for role, msg in st.session_state.chat_history:
        with st.chat_message(role):
            st.write(msg)

    user_input = st.chat_input("Ask about your finances...")
    if user_input:
        st.session_state.chat_history.append(("user", user_input))
        with st.chat_message("user"):
            st.write(user_input)

        response = get_bot_response(user_input)
        st.session_state.chat_history.append(("assistant", response))
        with st.chat_message("assistant"):
            st.write(response)                                            
