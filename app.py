from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__)
CORS(app)

API_KEY = "INNOVILLAGE2025"

# ===============================
# STORAGE DATA TERAKHIR
# ===============================
gps_data = {
    "fix": "0",
    "fix_status": "NO FIX",
    "satellites": "0",
    "hdop": None,
    "latitude": None,
    "longitude": None,
    "altitude": None,
    "timestamp": None
}

bme_data = {
    "temperature": None,
    "humidity": None,
    "pressure": None
}

fish_data = {}

last_pressure_weather = None

# ===============================
# WEATHER LOGIC (SAMA)
# ===============================
def predict_weather(temp, hum, pres, delta_pres=None):
    if delta_pres is not None and delta_pres <= -2.0:
        return "HUJAN LEBAT"

    if pres < 1006 and hum >= 80:
        return "HUJAN"

    if 1006 <= pres < 1012 and hum >= 70:
        return "MENDUNG"

    if pres > 1018 and hum < 60:
        return "CERAH"

    return "BERAWAN"

# ===============================
# HOME
# ===============================
@app.route("/")
def home():
    return "☁️ Smart Bagang Cloud API (COMPATIBLE MODE) RUNNING"

# ===============================
# RASPI → KIRIM DATA
# ===============================
@app.route("/api/iot", methods=["POST"])
def receive_iot():
    global gps_data, bme_data, fish_data

    if request.headers.get("X-API-KEY") != API_KEY:
        return jsonify({"error": "unauthorized"}), 401

    data = request.json

    gps_data.update(data.get("gps", {}))
    bme_data.update(data.get("bme280", {}))
    fish_data = data.get("fish", {})

    gps_data["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    return jsonify({"status": "ok"})

# ===============================
# WEBSITE → DATA IOT
# ===============================
@app.route("/api/iot", methods=["GET"])
def api_iot():
    return jsonify({
        "gps": gps_data,
        "bme280": bme_data,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

# ===============================
# WEATHER (SAMA PERSIS)
# ===============================
@app.route("/api/weather")
def api_weather():
    global last_pressure_weather

    temp = bme_data["temperature"]
    hum  = bme_data["humidity"]
    pres = bme_data["pressure"]

    delta_pres = None
    if last_pressure_weather is not None and pres is not None:
        delta_pres = round(pres - last_pressure_weather, 2)

    weather = predict_weather(temp, hum, pres, delta_pres)
    last_pressure_weather = pres

    return jsonify({
        "temperature": temp,
        "humidity": hum,
        "pressure": pres,
        "delta_pressure": delta_pres,
        "weather": weather,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

# ===============================
# FISH (DATA DARI RASPI)
# ===============================
@app.route("/api/fish")
def api_fish():
    return jsonify(fish_data)

# ===============================
# MAIN
# ===============================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
