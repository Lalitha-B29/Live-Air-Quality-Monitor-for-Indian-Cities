-- name: 1. Latest reading per city
SELECT r.city, r.timestamp, r.us_aqi, r.aqi_category, r.pm2_5
FROM aqi_readings r
JOIN (SELECT city, MAX(timestamp) AS max_ts FROM aqi_readings GROUP BY city) m
  ON r.city = m.city AND r.timestamp = m.max_ts
ORDER BY r.us_aqi DESC;

-- name: 2. City ranking by average AQI
SELECT city,
       ROUND(AVG(us_aqi), 1) AS avg_aqi,
       ROUND(MAX(us_aqi), 1) AS max_aqi,
       COUNT(*)              AS readings
FROM aqi_readings
GROUP BY city
ORDER BY avg_aqi DESC;

-- name: 3. Share of hours in each AQI category, per city
SELECT city, aqi_category,
       COUNT(*) AS hours,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY city), 1) AS pct_of_hours
FROM aqi_readings
GROUP BY city, aqi_category
ORDER BY city, hours DESC;

-- name: 4. Worst hour of the day for each city (highest average AQI)
WITH hourly AS (
    SELECT city, hour, ROUND(AVG(us_aqi), 1) AS avg_aqi,
           RANK() OVER (PARTITION BY city ORDER BY AVG(us_aqi) DESC) AS rnk
    FROM aqi_readings
    GROUP BY city, hour
)
SELECT city, hour AS worst_hour, avg_aqi
FROM hourly
WHERE rnk = 1
ORDER BY avg_aqi DESC;

-- name: 5. Weekday vs weekend average AQI
SELECT city,
       ROUND(AVG(CASE WHEN is_weekend = 0 THEN us_aqi END), 1) AS weekday_avg,
       ROUND(AVG(CASE WHEN is_weekend = 1 THEN us_aqi END), 1) AS weekend_avg
FROM aqi_readings
GROUP BY city
ORDER BY weekday_avg DESC;

-- name: 6. Days with daily average AQI above 100 (unhealthy for sensitive groups or worse)
WITH daily AS (
    SELECT city, DATE(timestamp) AS day, AVG(us_aqi) AS avg_aqi
    FROM aqi_readings
    GROUP BY city, DATE(timestamp)
)
SELECT city,
       SUM(CASE WHEN avg_aqi > 100 THEN 1 ELSE 0 END) AS days_above_100,
       COUNT(*) AS days_tracked
FROM daily
GROUP BY city
ORDER BY days_above_100 DESC;

-- name: 7. Daily average AQI with 3-day moving average (Delhi)
SELECT day, ROUND(avg_aqi, 1) AS daily_avg,
       ROUND(AVG(avg_aqi) OVER (ORDER BY day ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 1) AS moving_avg_3d
FROM (
    SELECT DATE(timestamp) AS day, AVG(us_aqi) AS avg_aqi
    FROM aqi_readings
    WHERE city = 'Delhi'
    GROUP BY DATE(timestamp)
)
ORDER BY day;
