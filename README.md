# 💰 AI-Powered Personal Finance Management System

An end-to-end personal finance management system that helps users track expenses, plan budgets, set savings goals, and get AI-driven predictions about their spending — all through an interactive dashboard.

\---

## 📌 About

Managing personal finances manually is tedious and error-prone. This system automates the process by combining rule-based automation with machine learning to give users a clear, actionable view of their money — from daily expense categorization to future spending predictions.

\---

## ✨ Features

* **Automated Expense Tracking** — Keyword-based categorization automatically sorts transactions into categories (food, travel, bills, etc.)
* **Budget Planning** — Set monthly budgets per category and track adherence in real time
* **Savings Goals** — Define savings targets and monitor progress
* **Predictive Analytics** — Uses Linear Regression and Random Forest models to forecast future expenses/savings trends
* **Rule-Based Chatbot** — Ask finance-related queries and get instant responses
* **Interactive Dashboard** — 5-tab Streamlit interface for a complete financial overview at a glance

\---

## 🛠️ Tech Stack

|Category|Tools|
|-|-|
|Language|Python|
|Data Handling|Pandas, NumPy|
|Machine Learning|scikit-learn (Linear Regression, Random Forest)|
|Database|SQLite|
|Frontend/Dashboard|Streamlit|

\---

## 📸 Screenshots

> \*(Add dashboard screenshots here — drag \& drop images into this section on GitHub, or use markdown: `!\[Dashboard](screenshots/dashboard.png)`)\*

|Dashboard|Budget Planner|Predictions|
|-|-|-|
|*screenshot coming soon*|*screenshot coming soon*|*screenshot coming soon*|

\---

## 🚀 How to Run Locally

1. **Clone the repository**

```bash
   git clone https://github.com/your-username/finance-management-system.git
   cd finance-management-system
   ```

2. **Create a virtual environment (optional but recommended)**

```bash
   python -m venv venv
   source venv/bin/activate   # Windows: venv\\Scripts\\activate
   ```

3. **Install dependencies**

```bash
   pip install -r requirements.txt
   ```

4. **Run the app**

```bash
   streamlit run app.py
   ```

5. Open the local URL shown in the terminal (usually `http://localhost:8501`)

\---

## 📁 Project Structure

```
finance-management-system/
│
├── app.py                 # Main Streamlit app
├── database/               # SQLite database files
├── modules/
│   ├── expense\_tracker.py
│   ├── budget\_planner.py
│   ├── savings\_goals.py
│   ├── predictor.py         # ML models (Linear Regression, Random Forest)
│   └── chatbot.py
├── requirements.txt
└── README.md
```

*(Adjust this to match your actual folder/file names)*

\---

## 🔮 Future Improvements

* Deploy on Streamlit Community Cloud for live demo access
* Add expense receipt image upload with OCR-based auto-entry
* Improve chatbot using NLP instead of rule-based logic
* Add multi-user login and authentication

\---

## 🔗 Connect

* **LinkedIn:** \[your LinkedIn URL]
* **Email:** \[your email]

\---

⭐ If you found this project useful, feel free to star the repo!

