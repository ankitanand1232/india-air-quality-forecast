import os 
import json 
import requests
from dotenv import load_dotenv
load_dotenv()
API_KEY = os.getenv("OPENAQ_API_KEY")
url = "https://api.openaq.org/v3/locations"
params = {
    "coordinates" : "28.6139,77.2090",
    "radius": 20000,
    "limit" : 5
    }
headers = {"X-API-KEY":API_KEY}
response = requests.get(url,params=params,headers=headers,timeout=30)
print("Status:",response.status_code)
data = response.json()
for loc in data["results"]:
    print(loc["id"], "|", loc["name"])

print(json.dumps(data["results"][0], indent=2))