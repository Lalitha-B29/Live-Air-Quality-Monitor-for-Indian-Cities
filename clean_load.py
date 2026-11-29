"""Step 2 & 3 - Clean with Pandas, then load into the SQL database (SQLite)."""
import os
import sqlite3

import pandas as pd

from config import DB_FILE, POLLUTANTS


def aqi_category(aqi):
    """US EPA AQI categories (note: not the Indian CPCB scale)."""
    if pd.isna(aqi):
        return None
    for limit, label in ((50, "Good"), (100, "Moderate"), (150, "Unhealthy for Sensitive Groups"),
                         (200, "Unhealthy"), (300, "Very Unhealthy")):
        if aqi <= limit:
            return label
    return "Hazardous"


def clean(df):
    """Standardise types, remove duplicates, drop invalid and future rows, add features."""
    before = len(df)
    df = df.copy()
    df["city"] = df["city"].str.strip().str.title()
    df["timestamp"] = pd.to_datetime(df.pop("time"), errors="coerce")
    for col in POLLUTANTS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["timestamp", "us_aqi", "pm2_5"])            # unusable rows
    now = pd.Timestamp.now(tz="Asia/Kolkata").tz_localize(None)
    df = df[df["timestamp"] <= now]                                       # drop forecast hours
    df = df[(df["us_aqi"] >= 0) & (df["us_aqi"] <= 500)]                  # sanity range
    df = df.drop_duplicates(subset=["city", "timestamp"])

    df["aqi_category"] = df["us_aqi"].apply(aqi_category)
    df["hour"] = df["timestamp"].dt.hour
    df["is_weekend"] = (df["timestamp"].dt.dayofweek >= 5).astype(int)
    df["timestamp"] = df["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")
    df = df.round(1)
    print(f"cleaned: {before} raw rows -> {len(df)} valid rows")
    return df


def load(df, schema_file="sql/schema.sql"):
    os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)
    conn = sqlite3.connect(DB_FILE)
    with open(schema_file) as f:
        conn.executescript(f.read())
    cols = ["city", "timestamp", "pm10", "pm2_5", "carbon_monoxide", "nitrogen_dioxide",
            "sulphur_dioxide", "ozone", "us_aqi", "aqi_category", "hour", "is_weekend"]
    before = conn.execute("SELECT COUNT(*) FROM aqi_readings").fetchone()[0]
    conn.executemany(
        f"INSERT OR IGNORE INTO aqi_readings ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
        df[cols].where(df[cols].notna(), None).values.tolist(),
    )
    conn.commit()
    after = conn.execute("SELECT COUNT(*) FROM aqi_readings").fetchone()[0]
    conn.close()
    print(f"loaded {after - before} new rows (table now has {after})")
