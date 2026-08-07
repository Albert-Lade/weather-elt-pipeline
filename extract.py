# extract.py
import os
import requests
from datetime import datetime, timezone
from google.cloud import bigquery
from dotenv import load_dotenv

load_dotenv()

PROJECT_ID = os.getenv("GCP_PROJECT_ID")
DATASET = "weather_raw"
TABLE = "weather_observations"

CITIES = [
    {"name": "Portland", "lat": 45.52, "lon": -122.68},
    {"name": "Seattle", "lat": 47.61, "lon": -122.33},
    {"name": "Raleigh", "lat": 35.78, "lon": -78.64},
    {"name": "Minneapolis", "lat": 44.98, "lon": -93.27},
    {"name": "Charlotte", "lat": 35.23, "lon": -80.84},
]

def fetch_weather(city):
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": city["lat"],
        "longitude": city["lon"],
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,precipitation",
        "timezone": "auto",
    }
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    return {
        "city": city["name"],
        "latitude": city["lat"],
        "longitude": city["lon"],
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "temperature_2m": data["current"]["temperature_2m"],
        "relative_humidity_2m": data["current"]["relative_humidity_2m"],
        "wind_speed_10m": data["current"]["wind_speed_10m"],
        "precipitation": data["current"]["precipitation"],
    }

def load_to_bigquery(rows):
    client = bigquery.Client(project=PROJECT_ID)
    table_id = f"{PROJECT_ID}.{DATASET}.{TABLE}"

    schema = [
        bigquery.SchemaField("city", "STRING"),
        bigquery.SchemaField("latitude", "FLOAT"),
        bigquery.SchemaField("longitude", "FLOAT"),
        bigquery.SchemaField("fetched_at", "TIMESTAMP"),
        bigquery.SchemaField("temperature_2m", "FLOAT"),
        bigquery.SchemaField("relative_humidity_2m", "FLOAT"),
        bigquery.SchemaField("wind_speed_10m", "FLOAT"),
        bigquery.SchemaField("precipitation", "FLOAT"),
    ]

    try:
        client.get_table(table_id)
    except Exception:
        table = bigquery.Table(table_id, schema=schema)
        client.create_table(table)
        print(f"Created table {table_id}")

    errors = client.insert_rows_json(table_id, rows)
    if errors:
        print("Errors inserting rows:", errors)
    else:
        print(f"Inserted {len(rows)} rows into {table_id}")

if __name__ == "__main__":
    all_rows = [fetch_weather(city) for city in CITIES]
    load_to_bigquery(all_rows)