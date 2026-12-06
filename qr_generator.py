import qrcode
from PIL import Image, ImageDraw, ImageFont

def escape_wifi(text):
    # Escape special characters so passwords with ; or : don't break the QR
    for ch in ["\\", ";", ",", ":", '"']:
        text = text.replace(ch, "\\" + ch)
    return text

def make_shop_poster(shop_name, ssid, password, upi_id, filename="shop_poster.png"):
    # 1. Build the Wi-Fi QR image
    wifi_text = f"WIFI:T:WPA;S:{escape_wifi(ssid)};P:{escape_wifi(password)};;"
    qr_img = qrcode.make(wifi_text).convert("RGB").resize((420, 420))

    # 2. Create a white poster canvas
    poster = Image.new("RGB", (600, 720), "white")
    draw = ImageDraw.Draw(poster)

    # 3. Load built-in font (Pillow 10+ supports size=)
    title_font = ImageFont.load_default(size=28)
    sub_font = ImageFont.load_default(size=18)

    # 4. Draw header, paste QR in center, draw offline fallback at bottom
    draw.text((300, 50), shop_name, fill="black", font=title_font, anchor="mm")
    draw.text((300, 95), "Scan Once: Auto-Join Wi-Fi & Pay", fill="#333333", font=sub_font, anchor="mm")

    poster.paste(qr_img, (90, 140))

    draw.text((300, 600), "No network at all? Dial *99# on your phone", fill="#b00020", font=sub_font, anchor="mm")
    draw.text((300, 640), f"UPI ID: {upi_id}", fill="black", font=sub_font, anchor="mm")

    poster.save(filename)
    print(f"Saved {filename} for {shop_name}")

if __name__ == "__main__":
    shop_name = input("Enter Shop Name: ")
    shop_wifi = input("Enter Shop Wi-Fi Name (SSID): ")
    shop_pass = input("Enter Shop Wi-Fi Password: ")
    upi_id = input("Enter Shop UPI ID: ")
    make_shop_poster(shop_name, shop_wifi, shop_pass, upi_id)