
import streamlit as st
import pandas as pd
import numpy as np
from utils.data_processing import add_time_columns, compute_agg, compute_yoy, compute_qoq, latest_periods
from utils.plotting import line_trend, bar_change

st.set_page_config(page_title="Vahan Investor Dashboard", layout="wide")

st.title("Vahan Investor-Style Dashboard")
st.caption("Demo built on a cached snapshot of public Vahan-style registration data. Replace with live extract via the included scraper when available.")

@st.cache_data
def load_data():
    df = pd.read_csv("data/vahan_sample_registrations_monthly.csv", parse_dates=["date"])
    return add_time_columns(df)

df = load_data()
from utils.data_processing import save_to_sqlite, query_data

# Save dataset into SQLite for SQL access
save_to_sqlite(df)

# Sidebar Filters
with st.sidebar:
    st.header("Filters")
    min_date, max_date = df['date'].min(), df['date'].max()
    start, end = st.date_input("Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
    cats = st.multiselect("Vehicle Categories", sorted(df["category"].unique().tolist()), default=sorted(df["category"].unique().tolist()))
    makers = st.multiselect("Manufacturers", sorted(df["manufacturer"].unique().tolist()))
    group_by = st.radio("Aggregate by", options=["Overall", "By Category", "By Manufacturer"], index=0, horizontal=False)
    st.markdown("---")
    st.caption("Tips: Use the top-right '•••' on charts to export PNG or data.")

# Apply Filters
mask = (df['date']>=pd.to_datetime(start)) & (df['date']<=pd.to_datetime(end)) & (df['category'].isin(cats))
if makers:
    mask = mask & (df['manufacturer'].isin(makers))
dff = df.loc[mask].copy()

# Aggregations for display
if group_by == "Overall":
    monthly = compute_agg(dff, ["date"]).rename(columns={"date":"date"})
    monthly["month"] = monthly["date"].dt.to_period("M").astype(str)
    quarterly = compute_agg(dff, ["quarter"]).rename(columns={"quarter":"quarter"})
    yearly = compute_agg(dff, ["year"]).rename(columns={"year":"year"})
    yoy = compute_yoy(monthly, "month", [])
    qoq = compute_qoq(quarterly, [])
    tabs = st.tabs(["Trend (Monthly)", "YoY % (Monthly)", "QoQ % (Quarterly)"])
    with tabs[0]:
        st.plotly_chart(line_trend(monthly, x="date", title="Total Registrations - Monthly"), use_container_width=True)
    with tabs[1]:
        st.plotly_chart(bar_change(yoy.dropna(subset=["yoy_pct"]), x="month", y="yoy_pct", title="YoY % Change (Total)"), use_container_width=True)
    with tabs[2]:
        st.plotly_chart(bar_change(qoq.dropna(subset=["qoq_pct"]), x="quarter", y="qoq_pct", title="QoQ % Change (Total)"), use_container_width=True)

elif group_by == "By Category":
    monthly = compute_agg(dff, ["date","category"])
    monthly["month"] = monthly["date"].dt.to_period("M").astype(str)
    quarterly = compute_agg(dff, ["quarter","category"]).rename(columns={"quarter":"quarter"})
    yoy = compute_yoy(monthly.rename(columns={"date":"date"}), "month", ["category"])
    qoq = compute_qoq(quarterly, ["category"])
    tabs = st.tabs(["Trend (Monthly)", "YoY % by Category", "QoQ % by Category"])
    with tabs[0]:
        st.plotly_chart(line_trend(monthly, x="date", color="category", title="Registrations by Category - Monthly"), use_container_width=True)
    with tabs[1]:
        st.plotly_chart(bar_change(yoy.dropna(subset=["yoy_pct"]), x="month", y="yoy_pct", color="category", title="YoY % by Category"), use_container_width=True)
    with tabs[2]:
        st.plotly_chart(bar_change(qoq.dropna(subset=["qoq_pct"]), x="quarter", y="qoq_pct", color="category", title="QoQ % by Category"), use_container_width=True)

else: # By Manufacturer
    monthly = compute_agg(dff, ["date","manufacturer","category"])
    monthly["month"] = monthly["date"].dt.to_period("M").astype(str)
    quarterly = compute_agg(dff, ["quarter","manufacturer","category"]).rename(columns={"quarter":"quarter"})
    yoy = compute_yoy(monthly, "month", ["manufacturer","category"])
    qoq = compute_qoq(quarterly, ["manufacturer","category"])
    tabs = st.tabs(["Trend (Monthly)", "YoY % by Maker", "QoQ % by Maker"])
    with tabs[0]:
        st.plotly_chart(line_trend(monthly, x="date", color="manufacturer", title="Registrations by Manufacturer - Monthly"), use_container_width=True)
    with tabs[1]:
        st.plotly_chart(bar_change(yoy.dropna(subset=["yoy_pct"]), x="month", y="yoy_pct", color="manufacturer", title="YoY % by Manufacturer"), use_container_width=True)
    with tabs[2]:
        st.plotly_chart(bar_change(qoq.dropna(subset=["qoq_pct"]), x="quarter", y="qoq_pct", color="manufacturer", title="QoQ % by Manufacturer"), use_container_width=True)

# Investor Snapshot
st.markdown("### Investor Snapshot")
latest_month = dff['date'].max().to_period("M").strftime("%Y-%m") if not dff.empty else None
if latest_month:
    # compute latest month totals and YoY
    base = dff.copy()
    base["month"] = base["date"].dt.to_period("M").astype(str)
    latest_df = base[base["month"]==latest_month]
    prev_year_month = (pd.Period(latest_month, freq="M") - 12).strftime("%Y-%m")
    prev_df = base[base["month"]==prev_year_month]
    total_latest = latest_df["registrations"].sum()
    total_prev = prev_df["registrations"].sum()
    yoy = ((total_latest/total_prev)-1)*100 if total_prev>0 else np.nan
    col1, col2, col3 = st.columns(3)
    col1.metric("Latest Month", latest_month)
    col2.metric("Total Registrations", f"{total_latest:,}", delta=f"{yoy:.1f}% YoY" if not np.isnan(yoy) else None)
    # Top makers momentum
    maker_latest = latest_df.groupby("manufacturer")["registrations"].sum().sort_values(ascending=False).head(5)
    maker_prev = prev_df.groupby("manufacturer")["registrations"].sum()
    movers = []
    for m, v in maker_latest.items():
        pv = maker_prev.get(m, np.nan)
        d = (v/pv - 1)*100 if pv and pv>0 else np.nan
        movers.append({"manufacturer": m, "latest": int(v), "yoy_pct": d})
    movers_df = pd.DataFrame(movers).sort_values("yoy_pct", ascending=False)
    col3.dataframe(movers_df, use_container_width=True)

st.info("Data source: Public Vahan dashboard (analytics.parivahan.gov.in). This app ships with a small cached sample for offline use. See README for live data extraction instructions.")

# --- SQL Demo Section with Filters ---
st.markdown("### Yearly Registrations (via SQL)")

# Build SQL WHERE clause dynamically
where_clauses = []
where_clauses.append(f"date >= '{start}'")
where_clauses.append(f"date <= '{end}'")

if cats:
    categories = "', '".join(cats)
    where_clauses.append(f"category IN ('{categories}')")

if makers:
    manufacturers = "', '".join(makers)
    where_clauses.append(f"manufacturer IN ('{manufacturers}')")

where_sql = " AND ".join(where_clauses)

sql = f"""
SELECT year, category, SUM(registrations) as registrations
FROM registrations
WHERE {where_sql}
GROUP BY year, category
ORDER BY year
"""
yearly_sql = query_data(sql)
st.dataframe(yearly_sql, use_container_width=True)


st.info("Data source: Public Vahan dashboard (analytics.parivahan.gov.in). This app ships with a small cached sample for offline use. See README for live data extraction instructions.")
