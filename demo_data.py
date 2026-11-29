"""SYNTHETIC data generator, used only to test the pipeline without internet.

This is NOT real air quality data. Use the live pipeline for real results.
"""
import math
import random

import pandas as pd

from config import CITIES, POLLUTANTS


def generate(days=14, seed=7):
    rng = random.Random(seed)
    end = pd.Timestamp.now(tz="Asia/Kolkata").tz_localize(None).floor("h")
    times = pd.date_range(end=end, periods=days * 24, freq="h")
    base = {c: rng.uniform(60, 220) for c in CITIES}
    rows = []
    for city in CITIES:
        for t in times:
            rush = 1 + 0.35 * math.exp(-((t.hour - 9) ** 2) / 8) + 0.45 * math.exp(-((t.hour - 21) ** 2) / 8)
            aqi = max(5, base[city] * rush * rng.uniform(0.8, 1.2))
            rows.append({
                "city": city, "time": t.strftime("%Y-%m-%dT%H:%M"),
                "pm10": aqi * 1.3, "pm2_5": aqi * 0.6, "carbon_monoxide": aqi * 4,
                "nitrogen_dioxide": aqi * 0.2, "sulphur_dioxide": aqi * 0.1,
                "ozone": rng.uniform(10, 90), "us_aqi": aqi,
            })
    return pd.DataFrame(rows, columns=["city", "time"] + POLLUTANTS)
