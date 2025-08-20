
import pandas as pd
import numpy as np
import sqlite3

def add_time_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df["year"] = df["date"].dt.year
    df["quarter"] = df["date"].dt.to_period("Q").astype(str)
    df["month"] = df["date"].dt.to_period("M").astype(str)
    return df

def compute_agg(df: pd.DataFrame, group_cols):
    g = df.groupby(group_cols, as_index=False)["registrations"].sum()
    return g

def compute_yoy(df: pd.DataFrame, time_col: str, group_cols: list):
    d = df.copy()
    # Handle time column → PeriodIndex
    if time_col == "month":
        key = pd.PeriodIndex(d["month"], freq="M")
        lag = 12
    elif time_col == "quarter":
        key = pd.PeriodIndex(d["quarter"].str.replace("Q","").str.replace("-","Q"), freq="Q")
        lag = 4
    elif time_col == "year":
        key = pd.PeriodIndex(d["year"].astype(str), freq="Y")
        lag = 1
    else:
        raise ValueError("Unsupported time_col: "+time_col)

    d["_key"] = key
    d = d.sort_values(group_cols+["_key"]) if group_cols else d.sort_values("_key")

    if group_cols:
        d["registrations_prev"] = d.groupby(group_cols)["registrations"].shift(lag)
    else:
        d["registrations_prev"] = d["registrations"].shift(lag)

    d["yoy_pct"] = (d["registrations"]/d["registrations_prev"] - 1.0) * 100.0
    return d.drop(columns=["_key"])


def compute_qoq(df: pd.DataFrame, group_cols: list):
    d = df.copy()

    # Ensure quarter is in format YYYY-Qn
    d["quarter"] = d["quarter"].str.strip()

    # Convert to Period type safely
    d["_key"] = pd.PeriodIndex(d["quarter"], freq="Q")

    d = d.sort_values(group_cols + ["_key"]) if group_cols else d.sort_values("_key")

    if group_cols:
        d["registrations_prev"] = d.groupby(group_cols)["registrations"].shift(1)
    else:
        d["registrations_prev"] = d["registrations"].shift(1)

    d["qoq_pct"] = (d["registrations"] / d["registrations_prev"] - 1.0) * 100.0
    return d.drop(columns=["_key"])


def latest_periods(df: pd.DataFrame):
    latest_month = df["date"].max().to_period("M").strftime("%Y-%m")
    latest_quarter = df["date"].max().to_period("Q").strftime("%YQ%q").replace("Q","-Q").replace("%q","")
    latest_year = int(df["date"].max().year)
    return latest_month, latest_quarter, latest_year

def save_to_sqlite(df, db_path="vahan.db", table_name="registrations"):
    """Save a DataFrame into SQLite database (overwrite if exists)."""
    try:
        conn = sqlite3.connect(db_path)
        df.to_sql(table_name, conn, if_exists="replace", index=False)
        conn.close()
    except Exception as e:
        print("SQLite save error:", e)

def query_data(sql, db_path="vahan.db"):
    """Run a SQL query and return result as DataFrame. Returns empty DataFrame if fails."""
    try:
        conn = sqlite3.connect(db_path)
        df = pd.read_sql_query(sql, conn)
        conn.close()
        return df
    except Exception as e:
        print("SQLite query error:", e)
        return pd.DataFrame()
