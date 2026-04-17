"""Data cleaning and preprocessing logic."""

from __future__ import annotations

import numpy as np
import pandas as pd


COLUMN_ALIASES = {
    "temperature": "avg_temp_c",
    "temp": "avg_temp_c",
    "temp_c": "avg_temp_c",
    "rainfall": "rainfall_mm",
    "rain": "rainfall_mm",
    "humidity": "humidity_pct",
    "humid": "humidity_pct",
    "timestamp": "date",
}


REQUIRED_COLUMNS = {"date", "region", "avg_temp_c", "rainfall_mm", "humidity_pct"}


def _month_to_season(month: int) -> str:
    if month in (12, 1, 2):
        return "Winter"
    if month in (3, 4, 5):
        return "Summer"
    if month in (6, 7, 8, 9):
        return "Monsoon"
    return "Post-Monsoon"


def clean_climate_data(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize schema, clean missing values, and engineer time columns."""
    data = df.copy()

    for old_col, new_col in COLUMN_ALIASES.items():
        if old_col in data.columns and new_col not in data.columns:
            data = data.rename(columns={old_col: new_col})

    missing_columns = REQUIRED_COLUMNS.difference(set(data.columns))
    if missing_columns:
        raise ValueError(
            "Input data is missing required columns: "
            + ", ".join(sorted(missing_columns))
        )

    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data = data.dropna(subset=["date", "region"]).copy()
    data["region"] = data["region"].astype(str).str.strip()

    numeric_cols = ["avg_temp_c", "rainfall_mm", "humidity_pct"]
    for column in numeric_cols:
        data[column] = pd.to_numeric(data[column], errors="coerce")

    data["month"] = data["date"].dt.month

    for column in numeric_cols:
        data[column] = data.groupby(["region", "month"])[column].transform(
            lambda s: s.fillna(s.median())
        )
        data[column] = data[column].fillna(data[column].median())

    data["rainfall_mm"] = data["rainfall_mm"].clip(lower=0)
    data["humidity_pct"] = data["humidity_pct"].clip(lower=0, upper=100)

    if "season" not in data.columns:
        data["season"] = data["month"].map(_month_to_season)
    else:
        data["season"] = data["season"].fillna("").astype(str).str.strip()
        data.loc[data["season"] == "", "season"] = data.loc[
            data["season"] == "", "month"
        ].map(_month_to_season)

    data["year"] = data["date"].dt.year
    data["day_of_year"] = data["date"].dt.dayofyear
    data["quarter"] = data["date"].dt.quarter

    data = data.sort_values(["region", "date"]).reset_index(drop=True)

    return data


def create_monthly_aggregate(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate daily data to monthly regional level."""
    monthly = (
        df.groupby(["region", pd.Grouper(key="date", freq="MS")], as_index=False)
        .agg(
            avg_temp_c=("avg_temp_c", "mean"),
            rainfall_mm=("rainfall_mm", "sum"),
            humidity_pct=("humidity_pct", "mean"),
            season=(
                "season",
                lambda s: s.mode().iloc[0] if not s.mode().empty else "Unknown",
            ),
        )
        .rename(columns={"date": "monthly_date"})
    )

    monthly = monthly.sort_values(["region", "monthly_date"]).reset_index(drop=True)
    monthly["year"] = monthly["monthly_date"].dt.year
    monthly["month"] = monthly["monthly_date"].dt.month
    monthly["time_index"] = monthly.groupby("region").cumcount()

    monthly["temp_3m_ma"] = monthly.groupby("region")["avg_temp_c"].transform(
        lambda s: s.rolling(window=3, min_periods=1).mean()
    )
    monthly["rain_3m_ma"] = monthly.groupby("region")["rainfall_mm"].transform(
        lambda s: s.rolling(window=3, min_periods=1).mean()
    )

    return monthly
