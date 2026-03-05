from flask import Flask, render_template, request
import requests
import os
from datetime import datetime

app = Flask(__name__)

RESEND_API_KEY = os.environ.get("RESEND_API_KEY")



def send_email(data):

    html_content = f"""
    <h2>New Website Visitor</h2>

    <h3>IP Information</h3>
    <p><b>IP Address:</b> {data['ip']}</p>
    <p><b>City:</b> {data['city']}</p>
    <p><b>Country:</b> {data['country']}</p>
    <p><b>Country Flag:</b></p>
    <img src="https://flagsapi.com/{data['countryCode']}/flat/64.png">

    <h3>GPS Location (User Consent)</h3>
    <p><b>Latitude:</b> {data['lat']}</p>
    <p><b>Longitude:</b> {data['lon']}</p>

    <p>
    <a href="https://maps.google.com/?q={data['lat']},{data['lon']}">
    Open in Google Maps
    </a>
    </p>

    <h3>Device Information</h3>
    <p><b>Device:</b> {data['device']}</p>
    <p><b>Browser:</b> {data['browser']}</p>
    <p><b>Operating System:</b> {data['platform']}</p>

    <h3>Visit Time</h3>
    <p>{data['time']}</p>
    """

    requests.post(
        "https://api.resend.com/emails",
        headers={
            "Authorization": f"Bearer {RESEND_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "from": "onboarding@resend.dev",
            "to": "astelpauly2002@gmail.com",
            "subject": "New Website Visitor",
            "html": html_content
        }
    )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/send_data", methods=["POST"])
def receive_data():

    ip = request.headers.get("X-Forwarded-For", request.remote_addr)

    ip_info = requests.get(f"http://ip-api.com/json/{ip}").json()

    data = request.get_json()

    visitor = {
        "ip": ip,
        "city": ip_info.get("city"),
        "country": ip_info.get("country"),
        "countryCode": ip_info.get("countryCode"),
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