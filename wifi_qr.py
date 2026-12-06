import qrcode

wifi_text = "WIFI:T:WPA;S:Pratham;P:123456789;;"
img = qrcode.make(wifi_text)
img.save("wifi_qr.png")
print("Saved wifi_qr.png")
