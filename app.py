from flask import Flask, render_template, request
import requests
import smtplib
from email.mime.text import MIMEText
import os
from datetime import datetime

app = Flask(__name__)

EMAIL = os.environ.get("EMAIL")
PASSWORD = os.environ.get("EMAIL_PASSWORD")


def send_email(data):

    subject = "New Website Visitor"

    body = f"""
New Visitor Detected

IP Address: {data['ip']}

Location:
City: {data['city']}
Country: {data['country']}
Country Flag: https://flagsapi.com/{data['countryCode']}/flat/64.png

GPS Location (User Consent):
Latitude: {data['lat']}
Longitude: {data['lon']}

Google Maps:
https://maps.google.com/?q={data['lat']},{data['lon']}

Device Info
Device Type: {data['device']}
Browser: {data['browser']}
Operating System: {data['platform']}

Time Visited: {data['time']}
"""

    msg = MIMEText(body)

    msg["Subject"] = subject
    msg["From"] = EMAIL
    msg["To"] = EMAIL

    server = smtplib.SMTP("smtp.gmail.com",587)
    server.starttls()
    server.login(EMAIL,PASSWORD)
    server.send_message(msg)
    server.quit()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/send_data",methods=["POST"])
def receive_data():

    ip = request.headers.get("X-Forwarded-For", request.remote_addr)

    ip_info = requests.get(f"http://ip-api.com/json/{ip}").json()

    city = ip_info.get("city")
    country = ip_info.get("country")
    countryCode = ip_info.get("countryCode")

    data = request.get_json()

    visitor = {
        "ip": ip,
        "city": city,
        "country": country,
        "countryCode": countryCode,
        "lat": data.get("latitude"),
        "lon": data.get("longitude"),
        "device": data.get("device"),
        "browser": data.get("browser"),
        "platform": data.get("platform"),
        "time": datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    }

    send_email(visitor)

    return "ok"


if __name__ == "__main__":
    app.run()