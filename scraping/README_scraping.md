
# Scraping & Data Collection Notes

**Public Source:** Vahan Public Dashboard — `https://analytics.parivahan.gov.in/analytics/publicdashboard/vahan?lang=en`

This project ships with a small cached sample dataset (`data/vahan_sample_registrations_monthly.csv`) so the Streamlit app runs offline.
For production, replace the sample with a fresh extract. Two practical paths:

## Option A — Manual Download (Recommended if available)
1. Open the Vahan Public Dashboard.
2. Use the filters to set the date range, and view *Top Makers by Registration* and *Vehicle Category Distribution*.
3. If the chart supports export (via menu), download CSV/Excel for the required views.
4. Save/merge the files into the standard schema:
   - `date` (month start), `year`, `quarter`, `category` (2W/3W/4W), `manufacturer`, `registrations`.

## Option B — Automated (Selenium)
Use `scraping/vahan_scraper.py` as a starting point.
- Loads the dashboard
- Waits for the key widgets
- Extracts series data (via chart DOM or XHR calls)
- Writes out CSV in **the same schema**

> **Important:** Endpoints/DOM structure may change; keep the scraper pinned to a driver version and add retries.

## Data Assumptions in Sample
- Categories are grouped as 2W, 3W, 4W.
- Monthly cadence, Jan-2023..Jul-2025.
- Manufacturer names are representative (Hero MotoCorp, Maruti Suzuki, etc.).
- Values are synthetic but seasonality and growth mimic India auto trends for demo purposes.

