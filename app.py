from flask import Flask, request, render_template, redirect, url_for, send_file
from qr_generator import make_shop_poster
from urllib.parse import urlencode
import sqlite3
import uuid
from datetime import datetime

app = Flask(__name__)

SHOP_NAME = "Mountain Cafe"
UPI_ID = "8273714966@nyes"
DB_NAME = "orders.db"

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                amount TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

@app.route("/")
@app.route("/pay")
def pay():
    raw_amount = request.args.get("amount", "").strip()
    amount = ""
    error = ""
    order_id = f"ORD-{uuid.uuid4().hex[:6].upper()}"
    upi_link = ""

    if raw_amount:
        try:
            value = float(raw_amount)
            if value <= 0:
                error = "Please enter an amount greater than 0."
            else:
                amount = str(int(value)) if value.is_integer() else f"{value:.2f}"
        except ValueError:
            error = "Please enter a valid number."

    if amount:
        params = urlencode({
            "pa": UPI_ID,
            "pn": SHOP_NAME,
            "am": amount,
            "cu": "INR",
            "tn": order_id,
        })
        upi_link = f"upi://pay?{params}"
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with sqlite3.connect(DB_NAME) as conn:
            conn.execute(
                "INSERT INTO orders (order_id, amount, status, created_at) VALUES (?, ?, ?, ?)",
                (order_id, amount, "pending", now),
            )

    return render_template(
        "pay.html",
        shop_name=SHOP_NAME,
        upi_id=UPI_ID,
        amount=amount,
        error=error,
        order_id=order_id,
        upi_link=upi_link,
    )

@app.route("/dashboard")
def dashboard():
    with sqlite3.connect(DB_NAME) as conn:
        conn.row_factory = sqlite3.Row
        orders = conn.execute("SELECT * FROM orders ORDER BY created_at DESC").fetchall()

    total_paid = sum(float(o["amount"]) for o in orders if o["status"] == "paid")
    pending_count = sum(1 for o in orders if o["status"] != "paid")

    return render_template(
        "dashboard.html",
        shop_name=SHOP_NAME,
        upi_id=UPI_ID,
        orders=orders,
        total_paid=f"{total_paid:.2f}".rstrip("0").rstrip("."),
        pending_count=pending_count,
    )

@app.route("/claimed/<order_id>", methods=["POST"])
def claimed(order_id):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute(
            "UPDATE orders SET status = 'claimed' WHERE order_id = ? AND status = 'pending'",
            (order_id,),
        )
    return render_template("pay.html", shop_name=SHOP_NAME, upi_id=UPI_ID, claimed_order=order_id)

@app.route("/mark-paid/<order_id>", methods=["POST"])
def mark_paid(order_id):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("UPDATE orders SET status = 'paid' WHERE order_id = ?", (order_id,))
    return redirect(url_for("dashboard"))

@app.route("/generate-poster", methods=["POST"])
def generate_poster():
    ssid = request.form.get("ssid", "").strip()
    password = request.form.get("password", "").strip()
    filename = "shop_poster.png"
    make_shop_poster(SHOP_NAME, ssid, password, UPI_ID, filename=filename)
    return send_file(filename, as_attachment=True)




    # Captive portal detection routes (Android, Apple, Windows)
@app.route("/generate_204")
@app.route("/gen_204")
@app.route("/hotspot-detect.html")
@app.route("/library/test/success.html")
@app.route("/connecttest.txt")
@app.route("/ncsi.txt")
def captive_portal_check():
    return redirect(url_for("pay"), code=302)

# Catch-all: if a phone asks for any unknown path, redirect to payment page
@app.errorhandler(404)
def page_not_found(e):
    return redirect(url_for("pay"), code=302)

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8000, debug=True)