"""Synthetic climate data generation for virtual simulation."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


REGION_BASE_TEMP_C = {
    "North": 17.5,
    "South": 27.5,
    "East": 24.0,
    "West": 25.0,
    "Central": 23.0,
}

REGION_RAIN_FACTOR = {
    "North": 0.80,
    "South": 1.00,
    "East": 1.20,
    "West": 0.90,
    "Central": 1.00,
}


@dataclass
class SimulationConfig:
    """Controls data simulation behavior."""

    start_date: str = "2000-01-01"
    end_date: str = "2024-12-31"
    regions: tuple[str, ...] = ("North", "South", "East", "West", "Central")
    seed: int = 42
    anomaly_fraction: float = 0.01
    missing_fraction: float = 0.01
    warming_rate_per_year_c: float = 0.03


def _month_to_season(month: int) -> str:
    if month in (12, 1, 2):
        return "Winter"
    if month in (3, 4, 5):
        return "Summer"
    if month in (6, 7, 8, 9):
        return "Monsoon"
    return "Post-Monsoon"


def generate_synthetic_climate_data(config: SimulationConfig) -> pd.DataFrame:
    """Generate realistic daily climate records with trend and seasonality."""
    rng = np.random.default_rng(config.seed)
    dates = pd.date_range(config.start_date, config.end_date, freq="D")

    records: list[pd.DataFrame] = []
    for region in config.regions:
        n = len(dates)
        day_of_year = dates.dayofyear.to_numpy()
        month = dates.month.to_numpy()
        year_progress = np.arange(n) / 365.25

        base_temp = REGION_BASE_TEMP_C.get(region, 23.0)
        rain_factor = REGION_RAIN_FACTOR.get(region, 1.0)

        seasonal_temp = 8.0 * np.sin(2 * np.pi * ((day_of_year - 30) / 365.25))
        warming_component = config.warming_rate_per_year_c * year_progress
        temp_noise = rng.normal(0.0, 1.6, n)
        avg_temp_c = base_temp + seasonal_temp + warming_component + temp_noise

        monsoon_peak = np.exp(-0.5 * ((month - 8) / 1.8) ** 2)
        winter_rain = 0.2 * np.exp(-0.5 * ((month - 1) / 1.2) ** 2)
        rainfall_mm = (15.0 + 95.0 * monsoon_peak + 20.0 * winter_rain) * rain_factor
        rainfall_mm = rainfall_mm + rng.gamma(shape=2.2, scale=2.5, size=n)

        humidity_pct = 44.0 + 0.24 * rainfall_mm - 0.35 * (avg_temp_c - 20.0)
        humidity_pct = humidity_pct + rng.normal(0.0, 4.5, n)

        region_df = pd.DataFrame(
            {
                "date": dates,
                "region": region,
                "avg_temp_c": avg_temp_c,
                "rainfall_mm": rainfall_mm,
                "humidity_pct": humidity_pct,
            }
        )
        records.append(region_df)

    df = pd.concat(records, ignore_index=True)
    df["season"] = df["date"].dt.month.map(_month_to_season)
    df["is_simulated_anomaly"] = False

    anomaly_count = max(1, int(len(df) * config.anomaly_fraction))
    anomaly_idx = rng.choice(df.index.to_numpy(), size=anomaly_count, replace=False)
    split_idx = anomaly_count // 2

    temp_idx = anomaly_idx[:split_idx]
    rain_idx = anomaly_idx[split_idx:]

    if len(temp_idx) > 0:
        temp_shock = rng.normal(loc=0.0, scale=7.0, size=len(temp_idx))
        df.loc[temp_idx, "avg_temp_c"] = df.loc[temp_idx, "avg_temp_c"] + temp_shock

    if len(rain_idx) > 0:
        rain_shock = rng.normal(loc=140.0, scale=45.0, size=len(rain_idx))
        df.loc[rain_idx, "rainfall_mm"] = df.loc[rain_idx, "rainfall_mm"] + rain_shock

    df.loc[anomaly_idx, "is_simulated_anomaly"] = True

    missing_count = max(1, int(len(df) * config.missing_fraction))
    for column in ["avg_temp_c", "rainfall_mm", "humidity_pct"]:
        missing_idx = rng.choice(df.index.to_numpy(), size=missing_count, replace=False)
        df.loc[missing_idx, column] = np.nan

    df["rainfall_mm"] = df["rainfall_mm"].clip(lower=0)
    df["humidity_pct"] = df["humidity_pct"].clip(lower=5, upper=100)

    numeric_cols = ["avg_temp_c", "rainfall_mm", "humidity_pct"]
    df[numeric_cols] = df[numeric_cols].round(2)

    return df.sort_values(["region", "date"]).reset_index(drop=True)


def save_simulated_dataset(df: pd.DataFrame, output_path: Path) -> Path:
    """Persist synthetic data to CSV."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    return output_path
