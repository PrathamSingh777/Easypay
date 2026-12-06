import qrcode

upitext = "upi://pay?pa=8273714966@nyes&pn=ShopName&am=1&cu=INR&tn=TestPay"
img = qrcode.make(upitext)
img.save("upi_qr.png")
print("Saved upi_qr.png")