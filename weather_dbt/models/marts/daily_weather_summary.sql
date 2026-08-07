SELECT
  city,
  date(fetched_at) as observation_date,
  round(avg(temperature_2m), 1) as avg_temperature,
  round(avg(relative_humidity_2m), 1) as avg_humidity,
  round(avg(wind_speed_10m), 1) as avg_wind_speed,
  sum(precipitation) as total_precipitation,
  count(*) as num_readings
FROM {{ ref('stg_weather_observations') }}
GROUP BY city, date(fetched_at)
ORDER BY city, observation_date