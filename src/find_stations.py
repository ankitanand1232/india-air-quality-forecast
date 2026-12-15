import os
import time
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()
HEADERS = {"X-API-Key": os.getenv("OPENAQ_API_KEY")}
URL = "https://api.openaq.org/v3/locations"

CITIES = {
    "Delhi": "28.6139,77.2090",
    "Mumbai": "19.0760,72.8777",
    "Kolkata": "22.5726,88.3639",
    "Chennai": "13.0827,80.2707",
    "Bengaluru": "12.9716,77.5946",
    "Hyderabad": "17.3850,78.4867",
}

rows = []
for city, coords in CITIES.items():
    params = {"coordinates": coords, "radius": 25000, "parameters_id": 2, "limit": 100}
    r = requests.get(URL, params=params, headers=HEADERS, timeout=30)
    if r.status_code != 200:
        print(city, "failed:", r.status_code, r.text[:200])
        continue
    for loc in r.json()["results"]:
        pm25 = next((s for s in loc["sensors"] if s["parameter"]["name"] == "pm25"), None)
        if pm25 is None:
            continue
        rows.append({
            "city": city,
            "location_id": loc["id"],
            "name": loc["name"],
            "pm25_sensor_id": pm25["id"],
            "first_utc": (loc.get("datetimeFirst") or {}).get("utc"),
            "last_utc": (loc.get("datetimeLast") or {}).get("utc"),
        })
    time.sleep(1)  # be polite to the API

df = pd.DataFrame(rows)
df["first_utc"] = pd.to_datetime(df["first_utc"])
df["last_utc"] = pd.to_datetime(df["last_utc"])

cutoff = pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=7)
df["is_active"] = df["last_utc"] >= cutoff

df.to_csv("data/raw/stations.csv", index=False)
print(df.groupby("city")["is_active"].agg(total="count", active="sum"))
print(df[df["is_active"]].sort_values(["city", "first_utc"]).to_string())