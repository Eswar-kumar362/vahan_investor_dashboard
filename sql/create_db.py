
import pandas as pd
import sqlite3
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "vahan_sample_registrations_monthly.csv"
DB = Path(__file__).resolve().parents[1] / "data" / "vahan.db"

def main():
    df = pd.read_csv(DATA, parse_dates=["date"])
    with sqlite3.connect(DB) as con:
        df.to_sql("registrations", con, if_exists="replace", index=False)
        # Helpful indices
        con.execute("CREATE INDEX IF NOT EXISTS idx_reg_date ON registrations(date)")
        con.execute("CREATE INDEX IF NOT EXISTS idx_reg_cat ON registrations(category)")
        con.execute("CREATE INDEX IF NOT EXISTS idx_reg_maker ON registrations(manufacturer)")
    print(f"Loaded {len(df):,} rows into {DB}")

if __name__ == "__main__":
    main()
