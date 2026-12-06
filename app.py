import uuid
from flask import Flask, request, render_template

app = Flask(__name__)

SHOP_NAME = "Mountain Cafe"
UPI_ID = "8273714966@nyes"

@app.route("/")
@app.route("/pay")
def pay():
    amount = request.args.get("amount", "").strip()
    order_id = f"ORD-{uuid.uuid4().hex[:6].upper()}"
    upi_link = ""

    if amount:
        upi_link = f"upi://pay?pa={UPI_ID}&pn={SHOP_NAME}&am={amount}&cu=INR&tn={order_id}"

    return render_template(
        "pay.html",
        shop_name=SHOP_NAME,
        upi_id=UPI_ID,
        amount=amount,
        order_id=order_id,
        upi_link=upi_link,
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)