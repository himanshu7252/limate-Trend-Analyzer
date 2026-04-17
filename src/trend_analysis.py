"""Climate trend analysis methods."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


sns.set_theme(style="whitegrid")


def _calc_monthly_slope(values: pd.Series) -> float:
    if len(values) < 2:
        return 0.0
    x = np.arange(len(values))
    slope, _ = np.polyfit(x, values.to_numpy(), 1)
    return float(slope)


def _warming_label(slope_per_year: float) -> str:
    if slope_per_year >= 0.25:
        return "High warming"
    if slope_per_year >= 0.10:
        return "Moderate warming"
    if slope_per_year > 0:
        return "Mild warming"
    if slope_per_year == 0:
        return "Stable"
    return "Cooling"


def analyze_region_trends(monthly_df: pd.DataFrame) -> pd.DataFrame:
    """Compute per-region yearly trend rates."""
    rows: list[dict] = []

    for region, region_df in monthly_df.groupby("region"):
        region_df = region_df.sort_values("monthly_date")
        temp_slope_month = _calc_monthly_slope(region_df["avg_temp_c"])
        rain_slope_month = _calc_monthly_slope(region_df["rainfall_mm"])

        temp_year = temp_slope_month * 12
        rain_year = rain_slope_month * 12

        rows.append(
            {
                "region": region,
                "annual_temp_change_c": round(temp_year, 4),
                "annual_rainfall_change_mm": round(rain_year, 4),
                "warming_label": _warming_label(temp_year),
            }
        )

    overall = monthly_df.groupby("monthly_date", as_index=False)[
        ["avg_temp_c", "rainfall_mm"]
    ].mean()
    overall_temp_year = _calc_monthly_slope(overall["avg_temp_c"]) * 12
    overall_rain_year = _calc_monthly_slope(overall["rainfall_mm"]) * 12
    rows.append(
        {
            "region": "Overall",
            "annual_temp_change_c": round(overall_temp_year, 4),
            "annual_rainfall_change_mm": round(overall_rain_year, 4),
            "warming_label": _warming_label(overall_temp_year),
        }
    )

    trend_df = pd.DataFrame(rows).sort_values("annual_temp_change_c", ascending=False)
    return trend_df.reset_index(drop=True)


def save_trend_summary(trend_df: pd.DataFrame, output_path: Path) -> Path:
    """Save trend summary table."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    trend_df.to_csv(output_path, index=False)
    return output_path


def plot_yearly_trends(monthly_df: pd.DataFrame, figures_dir: Path) -> dict[str, Path]:
    """Generate yearly trend plots for temperature and rainfall."""
    figures_dir.mkdir(parents=True, exist_ok=True)
    outputs: dict[str, Path] = {}

    yearly = monthly_df.groupby("year", as_index=False)[["avg_temp_c", "rainfall_mm"]].mean()

    x = yearly["year"].to_numpy()

    temp_slope, temp_intercept = np.polyfit(x, yearly["avg_temp_c"].to_numpy(), 1)
    temp_line = temp_slope * x + temp_intercept

    plt.figure(figsize=(11, 5))
    sns.lineplot(data=yearly, x="year", y="avg_temp_c", marker="o", label="Actual")
    plt.plot(x, temp_line, color="red", linewidth=2, label="Trend line")
    plt.title("Yearly Temperature Trend")
    plt.xlabel("Year")
    plt.ylabel("Temperature (C)")
    plt.legend()
    plt.tight_layout()
    temp_path = figures_dir / "yearly_temperature_trend.png"
    plt.savefig(temp_path, dpi=140)
    plt.close()
    outputs["yearly_temperature_trend"] = temp_path

    rain_slope, rain_intercept = np.polyfit(x, yearly["rainfall_mm"].to_numpy(), 1)
    rain_line = rain_slope * x + rain_intercept

    plt.figure(figsize=(11, 5))
    sns.lineplot(data=yearly, x="year", y="rainfall_mm", marker="o", label="Actual")
    plt.plot(x, rain_line, color="purple", linewidth=2, label="Trend line")
    plt.title("Yearly Rainfall Trend")
    plt.xlabel("Year")
    plt.ylabel("Rainfall (mm)")
    plt.legend()
    plt.tight_layout()
    rain_path = figures_dir / "yearly_rainfall_trend.png"
    plt.savefig(rain_path, dpi=140)
    plt.close()
    outputs["yearly_rainfall_trend"] = rain_path

    return outputs
