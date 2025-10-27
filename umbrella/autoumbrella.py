import smtplib
import requests
import time

# --- Get location ---
def get_location():
    """
    First asks user for GPS/City input (manual override).
    If skipped, falls back to IP-based detection.
    """
    use_manual = input("📍 Do you want to enter your location manually? (y/n): ").strip().lower()

    if use_manual == "y":
        city = input("Enter your city name: ").strip()
        try:
            # Use OpenWeather geocoding API to get lat/lon from city
            api_key = "cdaac453b63304c6cf6170c8c491ef57"
            geo_url = f"http://api.openweathermap.org/geo/1.0/direct?q={city}&limit=1&appid={api_key}"
            response = requests.get(geo_url)
            if response.status_code == 200 and response.json():
                data = response.json()[0]
                lat, lon = data['lat'], data['lon']
                return lat, lon, city
            else:
                print("❌ Could not find city via geocoding.")
        except Exception as e:
            print("❌ Manual location error:", e)

    # --- Fallback: IP-based location ---
    try:
        response = requests.get("http://ip-api.com/json/")
        if response.status_code == 200:
            data = response.json()
            lat = data.get("lat")
            lon = data.get("lon")
            city = data.get("city")
            return lat, lon, city
        else:
            print("❌ Error fetching location:", response.json())
    except Exception as e:
        print("❌ Location Error:", e)

    return None, None, None

# --- Weather function ---
def get_weather(lat, lon):
    api_key = "cdaac453b63304c6cf6170c8c491ef57"   # 🔑 Replace with your OpenWeather API key
    url = f"http://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric"
    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()
        temp = data['main']['temp']
        condition = data['weather'][0]['main']   # e.g., Rain, Mist, Clouds
        city = data['name']
        return temp, condition, city
    else:
        print("❌ Error fetching weather:", response.json().get("message"))
        return None, None, None

# --- Email function ---
def send_email(subject, body):
    try:
        smtp_object = smtplib.SMTP('smtp.gmail.com', 587)
        smtp_object.starttls()

        sender_email = "bhuvaneshwaritsms010@gmail.com"
        sender_pass = "ifqm ddde msbu vjti"  # 🔑 Gmail App Password
        receiver_email = "bhuvaneshwaritsms010@gmail.com"

        smtp_object.login(sender_email, sender_pass)

        msg = f"Subject:{subject}\n\n{body}".encode("utf-8")
        smtp_object.sendmail(sender_email, receiver_email, msg)
        smtp_object.quit()
        print("✅ Email Sent!")
    except Exception as e:
        print("❌ Email Error:", e)

# --- Umbrella Reminder ---
def umbrellaReminder():
    global last_alert
    lat, lon, city = get_location()

    if not lat or not lon:
        print("⚠️ Could not fetch location.")
        return

    temp, sky, city_name = get_weather(lat, lon)

    if not temp or not sky:
        return

    print(f"🌡️ Temp: {temp}°C, Sky: {sky}, City: {city_name}")

    # Check if condition is rainy/cloudy and not already alerted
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
        last_alert = (sky, city_name)   # ✅ update last alert with city & condition
    else:
        print("☀️ No umbrella needed right now.")

# --- Main Loop ---
last_alert = None   # to prevent duplicate mails for same weather
print("⏳ Umbrella Reminder Service is running...")

while True:
    umbrellaReminder()
    time.sleep(1800)  # ⏰ check every 30 minutes
