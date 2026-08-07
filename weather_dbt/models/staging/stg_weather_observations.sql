SELECT
  city,
  latitude,
  longitude,
  cast(fetched_at as timestamp) as fetched_at,
  temperature_2m,
  relative_humidity_2m,
  wind_speed_10m,
  precipitation
FROM {{ source('weather_raw', 'weather_observations') }}