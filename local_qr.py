import qrcode

url = "http://10.37.131.32:8000/pay?amount=1"
img = qrcode.make(url)
img.save("local_qr.png")
print("Saved local_qr.png")