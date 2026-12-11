# Easy Pay — Low-Network Hill-Station Payment System

A local-first Wi-Fi + Captive Portal + UPI payment system designed for hill-station shops and low-network areas.

## The Problem
In hill stations, tourists often have weak or missing mobile data, so scanning a standard payment QR fails to load or process.

## How It Works
```text
Customer Phone
   │  (1) Scans ONE Shop Poster QR (Wi-Fi credentials + *99# fallback)
   ▼
Shop Wi-Fi Router (OpenWRT / Raspberry Pi with nodogsplash + dnsmasq)
   │  (2) Captive portal intercepts OS check (/generate_204, /hotspot-detect.html)
   ▼
Local Flask Server (app.py)
   │  (3) Customer enters amount -> Order saved to SQLite (orders.db)
   │  (4) Opens UPI deep link (upi://pay?...) with amount & Order Ref pre-filled
   ▼
Shopkeeper Dashboard (/dashboard)
      Shows live order status (pending / claimed / paid) + total collected
```

**Offline Fallback:** If even Wi-Fi/internet is unavailable, the poster and payment page guide the customer to dial `*99#` (USSD) or call UPI 123PAY.

## Project Structure
- `app.py` — Flask web server (`/`, `/pay`, `/dashboard`, `/mark-paid/<id>`, `/claimed/<id>`, `/generate-poster`, and captive portal redirect routes)
- `qr_generator.py` — Generates printable shop QR posters (`shop_poster.png`) with Wi-Fi QR + `*99#` fallback text
- `templates/pay.html` — Mobile-friendly customer payment page with UPI deep link, Copy UPI ID, "I Have Completed Payment" button, and `*99#` / 123PAY fallback
- `templates/dashboard.html` — Shopkeeper dashboard with live totals, order verification, and poster download form
- `wifi_qr.py`, `upi_qr.py`, `local_qr.py` — Phase 1 learning scripts

## Running Locally
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 app.py
```
- Customer payment page: `http://<YOUR-LOCAL-IP>:8000/`
- Shopkeeper dashboard: `http://127.0.0.1:8000/dashboard`

## Hardware Deployment (Optional Phase 4 Upgrade)
To trigger the captive portal automatically when a phone joins Wi-Fi:
1. Run `app.py` on a **Raspberry Pi** (with `hostapd` + `dnsmasq` + `nodogsplash`) or point an **OpenWRT** router's `nodogsplash`/`opennds` splash URL to `http://<SERVER-IP>:8000/pay`.
2. `app.py` already handles `/generate_204` (Android), `/hotspot-detect.html` (Apple), `/connecttest.txt` (Windows), and unknown 404 paths with a `302` redirect to `/pay`.

