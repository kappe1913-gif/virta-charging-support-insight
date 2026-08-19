import os
import json
import requests

API_KEY = os.environ.get("OCM_API_KEY")
if not API_KEY:
    raise RuntimeError("Environment variable OCM_API_KEY is not set. See the README for setup instructions.")

URL = "https://api.openchargemap.io/v3/poi/"
PARAMS = {
    "output": "json",
    "countrycode": "FI",
    "maxresults": 8000,
    "key": API_KEY,
}

def main():
    response = requests.get(URL, params=PARAMS, timeout=30)
    response.raise_for_status()  # kastar fel t.ex. vid 401 (fel nyckel) eller 500

    stations = response.json()
    print(f"Fetched {len(stations)} charging stations in Finland.")

    os.makedirs("data/raw", exist_ok=True)
    with open("data/raw/finland_stations.json", "w", encoding="utf-8") as f:
        json.dump(stations, f, ensure_ascii=False, indent=2)

    print("Saved to data/raw/finland_stations.json")

if __name__ == "__main__":
    main()
    