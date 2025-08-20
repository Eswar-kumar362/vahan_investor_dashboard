
"""
Vahan Public Dashboard scraper (manufacturer-wise & category-wise).

This script demonstrates how to programmatically collect *public* aggregates
from https://analytics.parivahan.gov.in/analytics/publicdashboard/vahan

⚠️ NOTE
- Endpoints are not publicly documented; the dashboard is client-side and may change.
- Respect robots.txt and Terms of Use.
- Prefer manual export if an official 'Download' option is available.
- Use this script only for public, aggregated statistics; do not attempt PII scraping.

Approach
1. Use Selenium to load the public dashboard.
2. Wait for the "Top Makers by Registration" and "Vehicle Category Distribution" visualizations.
3. Extract series data from the chart DOM (ECharts/Highcharts options) or underlying XHR calls.
4. Save monthly maker-wise totals to CSV with columns:
   date, year, quarter, category (2W/3W/4W), manufacturer, registrations.

Run:
    python scraping/vahan_scraper.py --from 2024-01 --to 2025-07 --headless

Requires:
    pip install selenium webdriver-manager pandas

"""
import argparse
import time
import json
import pandas as pd
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

URL = "https://analytics.parivahan.gov.in/analytics/publicdashboard/vahan?lang=en"

def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="date_from", required=False, help="YYYY-MM", default=None)
    ap.add_argument("--to", dest="date_to", required=False, help="YYYY-MM", default=None)
    ap.add_argument("--headless", action="store_true")
    return ap.parse_args()

def main():
    args = parse_args()
    opts = Options()
    if args.headless:
        opts.add_argument("--headless=new")
    opts.add_argument("--window-size=1400,900")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=opts)
    driver.get(URL)
    time.sleep(5)  # initial load

    # TODO: If the page exposes XHR endpoints for "Top Makers", intercept via devtools protocol
    # For now, this script leaves a placeholder for extracting ECharts config dumps.

    # Placeholder DataFrame to show expected schema
    df = pd.DataFrame(columns=["date","year","quarter","category","manufacturer","registrations"])
    out_path = "data/vahan_sample_registrations_monthly.csv"
    df.to_csv(out_path, index=False)
    print(f"[INFO] Saved placeholder to {out_path}. Replace with real extraction when implemented.")

    driver.quit()

if __name__ == "__main__":
    main()
