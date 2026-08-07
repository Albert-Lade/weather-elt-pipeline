# Weather ELT Pipeline

An end-to-end ELT pipeline that extracts live weather data from the Open-Meteo API, lands it in Google BigQuery, and transforms it using dbt into analytics-ready daily summaries.

## Architecture

Open-Meteo API → Python extraction script → BigQuery (raw layer) → dbt staging models → dbt marts models

![Lineage Graph](lineage_graph.png)

## What it does

- Pulls current weather conditions (temperature, humidity, wind speed, precipitation) for 5 cities from the Open-Meteo API
- Lands raw JSON responses in BigQuery as an append-only landing table
- Uses dbt to clean and standardize the data in a staging layer
- Aggregates readings into a daily summary table (avg temperature, avg humidity, total precipitation, reading count) per city per day
- Validates data quality with dbt tests (not_null checks, accepted_values checks) on all key columns

## Tech stack

- **Python** — API extraction (`requests`), BigQuery client library
- **Google BigQuery** — data warehouse
- **dbt** — transformation, testing, documentation
- **Google Cloud SDK** — authentication via Application Default Credentials

## Project structure

\`\`\`
weather_pipeline/
├── extract.py                  # Pulls data from Open-Meteo, loads to BigQuery raw layer
├── weather_dbt/
│   ├── models/
│   │   ├── staging/
│   │   │   ├── sources.yml             # Source table definition
│   │   │   ├── stg_weather_observations.sql
│   │   │   └── schema.yml              # Column tests & documentation
│   │   └── marts/
│   │       └── daily_weather_summary.sql
│   └── dbt_project.yml
└── README.md
\`\`\`

## Design notes

- **Raw layer is append-only by design** — no deduplication or business logic happens at ingestion. This keeps the raw layer as a reliable, replayable source of truth; all transformation logic lives downstream in dbt.
- **Staging models are materialized as views** (lightweight, always reflect current raw data); **marts models are materialized as tables** (faster repeat queries on aggregated data).
- Authentication uses Application Default Credentials rather than downloaded service account key files, following current GCP security best practices.

## Running it

\`\`\`bash
# 1. Extract and load raw data
python extract.py

# 2. Run dbt transformations
cd weather_dbt
dbt run

# 3. Run data quality tests
dbt test

# 4. Generate documentation
dbt docs generate
dbt docs serve
\`\`\`