# FinanceFlow — Personal Finance Tracker

Local personal finance dashboard using Flask and SQLite, with INR amounts, transaction management, monthly budgets, spending charts and CSV export.

## Features

- Monthly income, expense and balance summaries
- Create, edit and delete transactions
- Monthly budgets and spending progress
- Category-wise doughnut charts
- CSV export and SQLite persistence
- Integer paise storage, input validation and CSRF protection

## Screenshots

### Dashboard
![Dashboard](Screenshot%202026-12-15%20164723.png)

### Expense analytics
![Expense analytics](Screenshot%202026-12-15%20164945.png)

### Transaction management
![Transactions](Screenshot%202026-12-15%20164740.png)

## Run on Windows

```powershell
git clone https://github.com/Lohith483735/personal-finance-tracker.git
cd personal-finance-tracker
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:5000.

## Tests

Run `python -m unittest discover -s tests -v`.

Local single-user prototype; no authentication. Do not expose to the internet or upload personal financial records. Charts use Chart.js via CDN. Dashboard, budget calculations and category chart verified on Windows. All six automated tests passed on Windows after the SQLite connection fix, and manual edit, delete and CSV export checks passed (user-confirmed).
