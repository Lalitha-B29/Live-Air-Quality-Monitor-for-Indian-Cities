"""Step 1 - Ingestion: pull hourly air quality data for each city from the API."""
import json
import urllib.parse
import urllib.request

import pandas as pd

from config import API_URL, CITIES, PAST_DAYS, POLLUTANTS, TIMEZONE


def parse_response(city, payload):
    """Turn one API response (dict) into a DataFrame of hourly rows."""
    hourly = payload["hourly"]
    df = pd.DataFrame(hourly)
    df.insert(0, "city", city)
    return df


def fetch_city(city, lat, lon, timeout=30):
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": ",".join(POLLUTANTS),
        "past_days": PAST_DAYS,
        "forecast_days": 1,
        "timezone": TIMEZONE,
    }
    url = f"{API_URL}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url, timeout=timeout) as resp:
        payload = json.load(resp)
    return parse_response(city, payload)


def fetch_all():
    frames = []
    for city, (lat, lon) in CITIES.items():
        try:
            frames.append(fetch_city(city, lat, lon))
            print(f"fetched {city}")
        except Exception as exc:  # keep going if one city fails
            print(f"FAILED {city}: {exc}")
    if not frames:
        raise RuntimeError("No data fetched. Check your internet connection.")
    return pd.concat(frames, ignore_index=True)
