import qrcode

base_url = "http://127.0.0.1:5500/index.html"

locations = {
    "Canteen": "canteen_qr.png",
    "Library": "library_qr.png",
    "Admin Office": "admin_office_qr.png"
}

for location, filename in locations.items():

    url = f"{base_url}?location={location.replace(' ', '%20')}"

    qr = qrcode.make(url)
    qr.save(filename)

    print(f"{filename} created successfully!")

print("All CrowdFlow QR codes generated!")