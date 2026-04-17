"""Exploratory data analysis helpers and plot generation."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


sns.set_theme(style="whitegrid")


def build_data_quality_summary(df: pd.DataFrame) -> dict:
    """Create high-level quality stats for reporting."""
    return {
        "rows": int(len(df)),
        "columns": int(df.shape[1]),
        "date_start": str(df["date"].min().date()),
        "date_end": str(df["date"].max().date()),
        "regions": int(df["region"].nunique()),
        "missing_percent": round(float(df.isna().mean().mean() * 100), 2),
    }


def save_data_quality_report(df: pd.DataFrame, output_path: Path) -> dict:
    """Save markdown report for data quality checks."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    summary = build_data_quality_summary(df)

    missing_by_column = (df.isna().mean() * 100).round(2).sort_values(ascending=False)

    lines = [
        "# Data Quality Summary",
        "",
        f"- Rows: {summary['rows']}",
        f"- Columns: {summary['columns']}",
        f"- Date Range: {summary['date_start']} to {summary['date_end']}",
        f"- Regions: {summary['regions']}",
        f"- Overall Missing %: {summary['missing_percent']}",
        "",
        "## Missing Percentage by Column",
        "",
        "| Column | Missing % |",
        "|---|---:|",
    ]

    for col_name, miss_pct in missing_by_column.items():
        lines.append(f"| {col_name} | {miss_pct} |")

    output_path.write_text("\n".join(lines), encoding="utf-8")
    return summary


def create_eda_visuals(monthly_df: pd.DataFrame, figures_dir: Path) -> dict[str, Path]:
    """Generate and save core EDA figures."""
    figures_dir.mkdir(parents=True, exist_ok=True)
    outputs: dict[str, Path] = {}

    overall = (
        monthly_df.groupby("monthly_date", as_index=False)[["avg_temp_c", "rainfall_mm"]]
        .mean()
        .sort_values("monthly_date")
    )

    plt.figure(figsize=(13, 5))
    sns.lineplot(
        data=monthly_df,
        x="monthly_date",
        y="avg_temp_c",
        hue="region",
        alpha=0.4,
        linewidth=1,
    )
    sns.lineplot(
        data=overall,
        x="monthly_date",
        y="avg_temp_c",
        color="black",
        linewidth=2.5,
        label="Overall Avg",
    )
    plt.title("Monthly Temperature Trend by Region")
    plt.xlabel("Month")
    plt.ylabel("Temperature (C)")
    plt.tight_layout()
    temp_fig = figures_dir / "temperature_trend.png"
    plt.savefig(temp_fig, dpi=140)
    plt.close()
    outputs["temperature_trend"] = temp_fig

    plt.figure(figsize=(13, 5))
    sns.lineplot(
        data=monthly_df,
        x="monthly_date",
        y="rainfall_mm",
        hue="region",
        alpha=0.45,
        linewidth=1,
    )
    sns.lineplot(
        data=overall,
        x="monthly_date",
        y="rainfall_mm",
        color="black",
        linewidth=2.5,
        label="Overall Avg",
    )
    plt.title("Monthly Rainfall Trend by Region")
    plt.xlabel("Month")
    plt.ylabel("Rainfall (mm)")
    plt.tight_layout()
    rain_fig = figures_dir / "rainfall_trend.png"
    plt.savefig(rain_fig, dpi=140)
    plt.close()
    outputs["rainfall_trend"] = rain_fig

    plt.figure(figsize=(9, 5))
    season_order = ["Winter", "Summer", "Monsoon", "Post-Monsoon"]
    sns.boxplot(
        data=monthly_df,
        x="season",
        y="avg_temp_c",
        order=season_order,
        color="#90c2e7",
    )
    plt.title("Seasonal Temperature Pattern")
    plt.xlabel("Season")
    plt.ylabel("Temperature (C)")
    plt.tight_layout()
    seasonal_fig = figures_dir / "seasonal_pattern_temp.png"
    plt.savefig(seasonal_fig, dpi=140)
    plt.close()
    outputs["seasonal_pattern_temp"] = seasonal_fig

    corr_cols = ["avg_temp_c", "rainfall_mm", "humidity_pct", "temp_3m_ma", "rain_3m_ma"]
    corr = monthly_df[corr_cols].corr(numeric_only=True)
    plt.figure(figsize=(7, 5))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1)
    plt.title("Correlation Heatmap")
    plt.tight_layout()
    corr_fig = figures_dir / "correlation_heatmap.png"
    plt.savefig(corr_fig, dpi=140)
    plt.close()
    outputs["correlation_heatmap"] = corr_fig

    yearly = (
        monthly_df.groupby(["year", "region"], as_index=False)[["avg_temp_c", "rainfall_mm"]]
        .mean()
        .sort_values(["year", "region"])
    )

    plt.figure(figsize=(12, 5))
    sns.lineplot(data=yearly, x="year", y="avg_temp_c", hue="region", marker="o")
    plt.title("Yearly Average Temperature Comparison")
    plt.xlabel("Year")
    plt.ylabel("Temperature (C)")
    plt.tight_layout()
    yearly_temp_fig = figures_dir / "yearly_temperature_comparison.png"
    plt.savefig(yearly_temp_fig, dpi=140)
    plt.close()
    outputs["yearly_temperature_comparison"] = yearly_temp_fig

    return outputs
