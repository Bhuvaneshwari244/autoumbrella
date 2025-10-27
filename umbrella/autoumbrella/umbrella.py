import smtplib
import requests
import time
from flask import Flask, request
from flask_cors import CORS
from threading import Thread

# --- Flask setup ---
app = Flask(__name__)
CORS(app)  # allow cross-origin requests from browser

# --- Global variables ---
current_lat = None
current_lon = None
current_city = None
last_alert = None

# --- Flask endpoint to receive GPS from browser ---
@app.route("/update_location", methods=["POST"])
def update_location():
    global current_lat, current_lon, current_city
    data = request.json
    current_lat = data.get("lat")
    current_lon = data.get("lon")

    # Reverse geocoding: get city from lat/lon
    api_key = "cdaac453b63304c6cf6170c8c491ef57"  # OpenWeather API Key
    try:
        resp = requests.get(f"http://api.openweathermap.org/geo/1.0/reverse?lat={current_lat}&lon={current_lon}&limit=1&appid={api_key}")
        if resp.status_code == 200 and resp.json():
            current_city = resp.json()[0]["name"]
        else:
            current_city = "Unknown"
    except Exception as e:
        print("❌ Reverse geocoding error:", e)
        current_city = "Unknown"

    print(f"📍 Location updated: {current_city} ({current_lat}, {current_lon})")
    return {"status": "ok"}

# --- Weather function ---
def get_weather(lat, lon):
    api_key = "cdaac453b63304c6cf6170c8c491ef57"
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric"
        r = requests.get(url)
        if r.status_code == 200:
            data = r.json()
            temp = data['main']['temp']
            condition = data['weather'][0]['main']
            city = data['name']
            return temp, condition, city
    except Exception as e:
        print("❌ Weather fetch error:", e)
    return None, None, None

# --- Email function ---
def send_email(subject, body):
    try:
        smtp = smtplib.SMTP('smtp.gmail.com', 587)
        smtp.starttls()
        sender_email = "bhuvaneshwaritsms010@gmail.com"
        sender_pass = "ifqm ddde msbu vjti"  # Gmail App Password
        receiver_email = "bhuvaneshwaritsms010@gmail.com"
        smtp.login(sender_email, sender_pass)
        msg = f"Subject:{subject}\n\n{body}".encode("utf-8")
        smtp.sendmail(sender_email, receiver_email, msg)
        smtp.quit()
        print("✅ Email sent")
    except Exception as e:
        print("❌ Email error:", e)

# --- Umbrella reminder loop ---
def umbrella_loop():
    global last_alert
    while True:
        if current_lat and current_lon:
            temp, sky, city_name = get_weather(current_lat, current_lon)
            if temp is not None and sky is not None:
                print(f"🌡️ {city_name}: {temp}°C, {sky}")
                if sky in ["Rain", "Rain And Snow", "Showers", "Thunderstorm", "Clouds"] and last_alert != (sky, city_name):
                    subject = f"🌂 Umbrella Reminder – {city_name}"
                    body = f"""
Hello,

Take an umbrella before leaving the house today!
Weather condition: {sky}
Temperature: {temp}°C
City: {city_name}

Stay safe!
"""
                    send_email(subject, body)
                    last_alert = (sky, city_name)
                else:
                    print("☀️ No umbrella needed right now.")
        else:
            print("⚠️ Waiting for live location from browser...")
        time.sleep(1800)  # check every 30 minutes

# --- Run Flask + background loop ---
if __name__ == "__main__":
    Thread(target=umbrella_loop).start()
    app.run(port=5000)
