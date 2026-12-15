# FinanceFlow — Personal Finance Tracker

Local personal finance dashboard using Flask and SQLite, with INR amounts, transaction management, monthly budgets, spending charts and CSV export.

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

Local single-user prototype; no authentication. Do not expose to the internet or upload personal financial records. Charts use Chart.js via CDN. Runtime testing pending.
