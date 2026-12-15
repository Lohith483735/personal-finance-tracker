from contextlib import contextmanager
import csv
import io
import os
import secrets
import sqlite3
from datetime import date
from decimal import Decimal, InvalidOperation
from flask import Flask, render_template, request, redirect, url_for, session, abort, Response

def create_app(config=None):
    app = Flask(__name__)
    app.config.update(SECRET_KEY=secrets.token_hex(32), DATABASE=os.path.join(app.instance_path, "finance.db"))
    if config:
        app.config.update(config)
    os.makedirs(app.instance_path, exist_ok=True)

    @contextmanager
    def db():
        conn = sqlite3.connect(app.config["DATABASE"])
        try:
            conn.row_factory = sqlite3.Row
            with conn:
                yield conn
        finally:
            conn.close()

    with db() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS transactions(id INTEGER PRIMARY KEY, day TEXT NOT NULL, kind TEXT NOT NULL CHECK(kind IN ('income','expense')), category TEXT NOT NULL, amount INTEGER NOT NULL CHECK(amount>0), note TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS budgets(month TEXT PRIMARY KEY, amount INTEGER NOT NULL CHECK(amount>0));
        """)

    def money(value):
        try:
            n = Decimal(value)
            if not n.is_finite() or n <= 0 or n > 100000000 or n != n.quantize(Decimal("0.01")):
                raise ValueError()
            return int(n * 100)
        except (InvalidOperation, ValueError, TypeError):
            abort(400, "Enter a positive amount with at most two decimal places.")

    def month_value(value):
        try:
            if len(value) != 7 or date.fromisoformat(value + "-01").strftime("%Y-%m") != value:
                raise ValueError()
            return value
        except (ValueError, TypeError):
            abort(400, "Invalid month")

    @app.before_request
    def csrf():
        if "csrf" not in session:
            session["csrf"] = secrets.token_hex(32)
        if request.method == "POST" and not secrets.compare_digest(request.form.get("csrf", ""), session["csrf"]):
            abort(403)

    @app.get("/")
    def index():
        month = month_value(request.args.get("month", date.today().strftime("%Y-%m")))
        with db() as conn:
            rows = conn.execute("SELECT * FROM transactions WHERE substr(day,1,7)=? ORDER BY day DESC,id DESC", (month,)).fetchall()
            budget = conn.execute("SELECT amount FROM budgets WHERE month=?", (month,)).fetchone()
        income = sum(r["amount"] for r in rows if r["kind"] == "income")
        expense = sum(r["amount"] for r in rows if r["kind"] == "expense")
        categories = {}
        for r in rows:
            if r["kind"] == "expense":
                categories[r["category"]] = categories.get(r["category"], 0) + r["amount"]
        return render_template("index.html", rows=rows, month=month, today=date.today().isoformat(), income=income, expense=expense, budget=budget["amount"] if budget else 0, categories=categories)

    @app.post("/transaction")
    def save():
        day = request.form.get("day", "")
        try:
            day = date.fromisoformat(day).isoformat()
        except ValueError:
            abort(400, "Invalid date")
        kind = request.form.get("kind")
        category = request.form.get("category", "").strip()
        note = request.form.get("note", "").strip()
        if kind not in ("income", "expense") or not category or len(category)>60 or len(note)>200:
            abort(400, "Invalid transaction")
        values = (day, kind, category, money(request.form.get("amount")), note)
        with db() as conn:
            ident = request.form.get("id")
            if ident:
                if not conn.execute("UPDATE transactions SET day=?,kind=?,category=?,amount=?,note=? WHERE id=?", (*values, ident)).rowcount:
                    abort(404)
            else:
                conn.execute("INSERT INTO transactions(day,kind,category,amount,note) VALUES(?,?,?,?,?)", values)
        return redirect(url_for("index", month=day[:7]))

    @app.post("/delete/<int:ident>")
    def delete(ident):
        with db() as conn:
            conn.execute("DELETE FROM transactions WHERE id=?", (ident,))
        return redirect(url_for("index", month=month_value(request.form.get("month",""))))

    @app.post("/budget")
    def budget():
        month = month_value(request.form.get("month",""))
        with db() as conn:
            conn.execute("INSERT INTO budgets VALUES(?,?) ON CONFLICT(month) DO UPDATE SET amount=excluded.amount", (month, money(request.form.get("amount"))))
        return redirect(url_for("index", month=month))

    @app.get("/export")
    def export():
        month = month_value(request.args.get("month", date.today().strftime("%Y-%m")))
        out = io.StringIO()
        writer = csv.writer(out)
        writer.writerow(["Date","Type","Category","Amount INR","Note"])
        def safe(s):
            return "'" + s if s.lstrip().startswith(("=", "+", "-", "@")) or s.startswith(("\t","\r","\n")) else s
        with db() as conn:
            for r in conn.execute("SELECT * FROM transactions WHERE substr(day,1,7)=? ORDER BY day", (month,)):
                writer.writerow([r["day"],r["kind"],safe(r["category"]),f'{Decimal(r["amount"])/100:.2f}',safe(r["note"])])
        return Response(out.getvalue(), mimetype="text/csv", headers={"Content-Disposition":f"attachment; filename=finance-{month}.csv"})
    return app

if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=False)
