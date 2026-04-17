"""Automated markdown report generation."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def write_markdown_report(
    output_path: Path,
    dataset_info: dict,
    trend_df: pd.DataFrame,
    anomaly_df: pd.DataFrame,
    forecast_df: pd.DataFrame,
    forecast_metrics: dict,
    generated_assets: dict,
) -> Path:
    """Write a project summary report in markdown."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    anomalies = anomaly_df[anomaly_df["anomaly_flag"]].copy()
    top_anomaly = anomalies.sort_values("anomaly_score", ascending=False).head(1)

    overall_row = trend_df[trend_df["region"] == "Overall"].head(1)
    if overall_row.empty:
        overall_temp_change = "N/A"
    else:
        overall_temp_change = str(overall_row["annual_temp_change_c"].iloc[0])

    forecast_preview = forecast_df.head(6).to_csv(index=False)
    trend_preview = trend_df.to_csv(index=False)

    top_anomaly_csv = (
        top_anomaly[
            ["region", "monthly_date", "avg_temp_c", "rainfall_mm", "anomaly_score", "anomaly_reason"]
        ].to_csv(index=False)
        if not top_anomaly.empty
        else "No anomalies detected\n"
    )

    lines = [
        "# Climate Trend Analyzer Report",
        "",
        "## Dataset Snapshot",
        f"- Source Mode: {dataset_info.get('source_mode', 'Unknown')}",
        f"- Rows: {dataset_info.get('rows', 0)}",
        f"- Date Range: {dataset_info.get('date_range', 'N/A')}",
        f"- Regions: {dataset_info.get('regions', 0)}",
        "",
        "## Trend Insights",
        f"- Overall annual temperature change (C/year): {overall_temp_change}",
        "",
        "```csv",
        trend_preview.strip(),
        "```",
        "",
        "## Anomaly Insights",
        f"- Total monthly anomalies detected: {len(anomalies)}",
        "",
        "```csv",
        top_anomaly_csv.strip(),
        "```",
        "",
        "## Forecast Insights",
        f"- MAE: {forecast_metrics.get('mae', 'N/A')}",
        f"- RMSE: {forecast_metrics.get('rmse', 'N/A')}",
        "",
        "```csv",
        forecast_preview.strip(),
        "```",
        "",
        "## Generated Assets",
    ]

    for name, path in generated_assets.items():
        lines.append(f"- {name}: {path}")

    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path
