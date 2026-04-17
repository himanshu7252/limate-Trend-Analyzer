"""Streamlit dashboard for Climate Trend Analyzer outputs."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MONTHLY_PATH = PROJECT_ROOT / "data" / "processed" / "climate_monthly.csv"
TREND_PATH = PROJECT_ROOT / "outputs" / "tables" / "trend_summary.csv"
ANOMALY_PATH = PROJECT_ROOT / "outputs" / "tables" / "anomaly_summary.csv"
FORECAST_PATH = PROJECT_ROOT / "outputs" / "tables" / "temperature_forecast.csv"


st.set_page_config(page_title="Climate Trend Analyzer", layout="wide")
st.title("Climate Trend Analyzer Dashboard")
st.caption("Run `python main.py` first to generate processed data and outputs.")

if not MONTHLY_PATH.exists():
    st.warning("Monthly data not found. Run the pipeline first.")
    st.stop()

monthly = pd.read_csv(MONTHLY_PATH, parse_dates=["monthly_date"])

region_options = ["All"] + sorted(monthly["region"].unique().tolist())
selected_region = st.sidebar.selectbox("Select Region", region_options)

if selected_region == "All":
    filtered = monthly.copy()
else:
    filtered = monthly[monthly["region"] == selected_region].copy()

kpi_col1, kpi_col2, kpi_col3 = st.columns(3)
kpi_col1.metric("Rows", f"{len(filtered):,}")
kpi_col2.metric("Avg Temp (C)", f"{filtered['avg_temp_c'].mean():.2f}")
kpi_col3.metric("Avg Rainfall (mm)", f"{filtered['rainfall_mm'].mean():.2f}")

fig_temp = px.line(
    filtered,
    x="monthly_date",
    y="avg_temp_c",
    color="region" if selected_region == "All" else None,
    title="Monthly Temperature Trend",
)
fig_rain = px.line(
    filtered,
    x="monthly_date",
    y="rainfall_mm",
    color="region" if selected_region == "All" else None,
    title="Monthly Rainfall Trend",
)

col1, col2 = st.columns(2)
col1.plotly_chart(fig_temp, use_container_width=True)
col2.plotly_chart(fig_rain, use_container_width=True)

fig_season = px.box(
    filtered,
    x="season",
    y="avg_temp_c",
    color="season",
    title="Seasonal Temperature Distribution",
)
st.plotly_chart(fig_season, use_container_width=True)

if ANOMALY_PATH.exists():
    anomaly_df = pd.read_csv(ANOMALY_PATH, parse_dates=["monthly_date"])
    st.subheader("Top Detected Anomalies")
    st.dataframe(
        anomaly_df[
            [
                "region",
                "monthly_date",
                "avg_temp_c",
                "rainfall_mm",
                "anomaly_score",
                "anomaly_reason",
            ]
        ].head(20),
        use_container_width=True,
    )

if TREND_PATH.exists():
    trend_df = pd.read_csv(TREND_PATH)
    st.subheader("Trend Summary")
    st.dataframe(trend_df, use_container_width=True)

if FORECAST_PATH.exists():
    forecast_df = pd.read_csv(FORECAST_PATH, parse_dates=["monthly_date"])
    fig_forecast = px.line(
        forecast_df,
        x="monthly_date",
        y="forecast_temp_c",
        title="Forecasted Temperature (Next Months)",
    )
    st.plotly_chart(fig_forecast, use_container_width=True)
