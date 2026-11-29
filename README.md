# India AQI Live Monitor

An end-to-end data pipeline that pulls **hourly air quality data for 10 Indian cities** from a public API, cleans it with Pandas, stores it in a SQL database, and answers analysis questions with SQL. The output is designed to feed a Power BI dashboard.

## Business questions answered
1. Which cities have the worst air quality right now, and on average?
2. At what hour of the day is pollution worst in each city?
3. How many days exceed an AQI of 100 (unhealthy for sensitive groups or worse)?
4. Is air quality different on weekdays and weekends?
5. What is the short-term trend (3-day moving average)?

## Pipeline
```
Open-Meteo Air Quality API (hourly, free, no key)
        |
        v
fetch_data.py   -> raw hourly readings per city
        |
        v
clean_load.py   -> Pandas: fix types, drop nulls/duplicates/future hours,
                   sanity-check ranges, add AQI category, hour, weekend flag
        |
        v
SQLite database (data/aqi.db)  -> UNIQUE(city, timestamp), safe to re-run
        |
        v
sql/analysis_queries.sql  -> window functions, CTEs, aggregations
        |
        v
Power BI dashboard
```

## Project structure
```
india-aqi-live-monitor/
├── run_pipeline.py
├── requirements.txt
├── sql/
│   ├── schema.sql
│   └── analysis_queries.sql
└── src/
    ├── config.py          # cities, API settings
    ├── fetch_data.py      # ingestion
    ├── clean_load.py      # cleaning + loading
    ├── run_queries.py     # runs the SQL analysis
    └── demo_data.py       # SYNTHETIC data for offline testing only
```

## Run it
```bash
pip install -r requirements.txt
python run_pipeline.py --report        # live data + analysis
```
Run `python run_pipeline.py` again any time. Each run pulls the last 7 days and adds only new rows, so the database grows over time. To collect data continuously, schedule it hourly or daily with Windows Task Scheduler or cron.

To test without internet, use `python run_pipeline.py --demo --report`. This uses **synthetic data** and the results mean nothing; never present them as real findings.

## Tech stack
Python (Pandas, urllib), SQL (SQLite; queries use CTEs and window functions and port easily to PostgreSQL or BigQuery), Power BI

## Data source and notes
- Data: [Open-Meteo Air Quality API](https://open-meteo.com/en/docs/air-quality-api), modelled air quality estimates, not ground-station measurements.
- AQI values are on the **US EPA scale**, not India's CPCB scale.

## Findings
_Add 3-5 findings here after your own live run, with numbers (for example, "Delhi's worst hour was 21:00 with an average AQI of X")._

## Dashboard
_Add Power BI screenshots here after connecting Power BI to `data/aqi.db` (via an SQLite ODBC driver) or to a CSV export of the `aqi_readings` table._

## Possible improvements
- Move storage to PostgreSQL or BigQuery
- Add weather data (temperature, wind) to study its effect on AQI
- Alerts when a city crosses an AQI threshold
