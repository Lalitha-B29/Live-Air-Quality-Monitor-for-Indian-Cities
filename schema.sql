CREATE TABLE IF NOT EXISTS aqi_readings (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    city             TEXT NOT NULL,
    timestamp        TEXT NOT NULL,          -- local time, 'YYYY-MM-DD HH:MM:SS'
    pm10             REAL,
    pm2_5            REAL,
    carbon_monoxide  REAL,
    nitrogen_dioxide REAL,
    sulphur_dioxide  REAL,
    ozone            REAL,
    us_aqi           REAL NOT NULL,
    aqi_category     TEXT,
    hour             INTEGER,
    is_weekend       INTEGER,
    UNIQUE (city, timestamp)                 -- re-running the pipeline never creates duplicates
);

CREATE INDEX IF NOT EXISTS idx_city_time ON aqi_readings (city, timestamp);
