
# Vahan Investor Dashboard (Streamlit)

A simple investor-focused dashboard for Indian vehicle registrations using public **Vahan** data, with YoY & QoQ growth, filters, and clean visuals.

## Features
- Date range selection
- Filters by **vehicle category** (2W/3W/4W) and **manufacturer**
- YoY (year-over-year) and QoQ (quarter-over-quarter) growth for
  - **Total vehicles by category**
  - **Each manufacturer**
- Trend lines & % change bar charts
- Investor snapshot (latest month momentum)
- Modular, readable Python code
- Optional SQL (SQLite) data layer

## Quickstart
```bash
# 1) Create & activate a venv (recommended)
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 2) Install dependencies
pip install -r requirements.txt

# 3) (Optional) Load CSV into SQLite
python sql/create_db.py

# 4) Run the Streamlit app
streamlit run app.py
```

The app ships with a cached sample dataset in `data/vahan_sample_registrations_monthly.csv` so it runs offline.

## Data Source & Collection
- **Public Vahan Dashboard:** https://analytics.parivahan.gov.in/analytics/publicdashboard/vahan?lang=en
- This repo includes a **scraping guide** and a **Selenium stub** in `scraping/` to help you export *manufacturer-wise* and *category-wise* monthly totals.
- If an official **Download/Export** button is present, prefer manual export and keep the raw CSV in `data/`.

### Schema
`date, year, quarter, category, manufacturer, registrations`

### Replacing the Sample with Live Data
Place your fresh CSV at `data/vahan_sample_registrations_monthly.csv` (same columns). The app will pick it up automatically.

## SQL Usage (Optional)
We include a minimal SQLite loader:
```bash
python sql/create_db.py
```
Now you can query `data/vahan.db` using standard SQL.
Example query idea:
```sql
-- Total 4W in 2024 by maker
SELECT manufacturer, SUM(registrations) AS regs
FROM registrations
WHERE category='4W' AND strftime('%Y', date)='2024'
GROUP BY manufacturer
ORDER BY regs DESC;
```

## Project Structure
```
.
├── app.py                         # Streamlit dashboard
├── utils/
│   ├── data_processing.py         # Aggregations & YoY/QoQ logic
│   └── plotting.py                # Plotly chart helpers
├── data/
│   ├── vahan_sample_registrations_monthly.csv
│   └── vahan.db                   # (created by sql/create_db.py)
├── sql/
│   └── create_db.py               # Load CSV → SQLite
├── scraping/
│   ├── README_scraping.md         # How to collect/refresh data
│   └── vahan_scraper.py           # Selenium stub
├── requirements.txt
├── README.md
└── LICENSE
```

## Investor Insights (from sample snapshot)
- 2W segment shows steady YoY growth with festive boosts (Oct/Nov) and March seasonality.
- Among 4W, **Maruti Suzuki** leads unit share; **Tata Motors** shows improved YoY during festive months, indicating potential order book strength.
- 3W electrification leaders (Mahindra Electric 3W, Piaggio 3W) display higher QoQ volatility; watch policy and financing trends.

> Replace the sample with the latest Vahan extract for real insights.

## Video Walkthrough
Record a short screen capture (≤ 5 minutes) showing:
1. What you built
2. How to use filters and read YoY/QoQ
3. 2–3 investor takeaways

Upload as **YouTube (unlisted)** or **Drive** and paste the link here in the README.

## Roadmap
- Direct ingestion from Vahan's public API/exports
- State-wise drilldowns & EV segmentation
- Cohort-style retention for re-registrations/permits
- Alerting: maker/category momentum flags via email

## License
MIT
