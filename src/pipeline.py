"""End-to-end pipeline orchestration for Climate Trend Analyzer."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from src.anomaly_detection import detect_anomalies, save_anomaly_outputs
from src.config import DEFAULT_CONFIG
from src.data_generation import (
    SimulationConfig,
    generate_synthetic_climate_data,
    save_simulated_dataset,
)
from src.data_loader import load_climate_data
from src.eda import create_eda_visuals, save_data_quality_report
from src.features import build_feature_table
from src.forecasting import forecast_temperature, plot_forecast
from src.preprocessing import clean_climate_data, create_monthly_aggregate
from src.reporting import write_markdown_report
from src.trend_analysis import analyze_region_trends, plot_yearly_trends, save_trend_summary


def _rel(path: Path, base: Path) -> str:
    try:
        return str(path.relative_to(base))
    except ValueError:
        return str(path)


def _save_dataframe(df: pd.DataFrame, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return path


def run_pipeline(
    use_public_data: bool = False,
    public_data_path: str | None = None,
    start_date: str = "2000-01-01",
    end_date: str = "2024-12-31",
    forecast_horizon: int = 12,
    anomaly_contamination: float = 0.03,
    seed: int = 42,
) -> dict[str, Any]:
    """Run full climate analysis workflow from raw data to report."""
    config = DEFAULT_CONFIG
    config.ensure_directories()

    if use_public_data:
        if not public_data_path:
            raise ValueError("public_data_path must be provided when use_public_data=True")
        source_path = Path(public_data_path).expanduser()
        if not source_path.is_absolute():
            source_path = config.project_root / source_path
        source_mode = "Public Dataset"
    else:
        source_mode = "Virtual Simulation"
        simulation_config = SimulationConfig(
            start_date=start_date,
            end_date=end_date,
            seed=seed,
        )
        synthetic_df = generate_synthetic_climate_data(simulation_config)
        source_path = config.data_raw_dir / "synthetic_climate_data.csv"
        save_simulated_dataset(synthetic_df, source_path)

    raw_df = load_climate_data(source_path)
    clean_df = clean_climate_data(raw_df)
    monthly_df = create_monthly_aggregate(clean_df)
    feature_df = build_feature_table(monthly_df)

    clean_daily_path = _save_dataframe(
        clean_df, config.data_processed_dir / "climate_daily_cleaned.csv"
    )
    monthly_path = _save_dataframe(monthly_df, config.data_processed_dir / "climate_monthly.csv")
    features_path = _save_dataframe(
        feature_df, config.data_processed_dir / "climate_monthly_features.csv"
    )

    quality_report_path = config.reports_generated_dir / "data_quality_summary.md"
    quality_summary = save_data_quality_report(clean_df, quality_report_path)

    eda_figures = create_eda_visuals(monthly_df, config.outputs_figures_dir)

    trend_df = analyze_region_trends(monthly_df)
    trend_table_path = save_trend_summary(
        trend_df, config.outputs_tables_dir / "trend_summary.csv"
    )
    trend_figures = plot_yearly_trends(monthly_df, config.outputs_figures_dir)

    anomaly_df = detect_anomalies(feature_df, contamination=anomaly_contamination)
    anomaly_assets = save_anomaly_outputs(
        anomaly_df, config.outputs_tables_dir, config.outputs_figures_dir
    )

    history_df, future_df, forecast_metrics = forecast_temperature(
        monthly_df, forecast_horizon=forecast_horizon
    )
    history_table_path = _save_dataframe(
        history_df, config.outputs_tables_dir / "temperature_model_history.csv"
    )
    forecast_table_path = _save_dataframe(
        future_df, config.outputs_tables_dir / "temperature_forecast.csv"
    )
    forecast_figure_path = plot_forecast(
        history_df,
        future_df,
        config.outputs_figures_dir / "temperature_forecast.png",
    )

    generated_assets: dict[str, str] = {
        "clean_daily_data": _rel(clean_daily_path, config.project_root),
        "monthly_data": _rel(monthly_path, config.project_root),
        "monthly_features": _rel(features_path, config.project_root),
        "quality_report": _rel(quality_report_path, config.project_root),
        "trend_summary": _rel(trend_table_path, config.project_root),
        "model_history": _rel(history_table_path, config.project_root),
        "forecast_table": _rel(forecast_table_path, config.project_root),
        "forecast_plot": _rel(forecast_figure_path, config.project_root),
    }

    for asset_name, asset_path in {**eda_figures, **trend_figures, **anomaly_assets}.items():
        generated_assets[asset_name] = _rel(asset_path, config.project_root)

    report_path = write_markdown_report(
        output_path=config.reports_generated_dir / "climate_project_report.md",
        dataset_info={
            "source_mode": source_mode,
            "rows": int(len(clean_df)),
            "date_range": f"{clean_df['date'].min().date()} to {clean_df['date'].max().date()}",
            "regions": int(clean_df["region"].nunique()),
        },
        trend_df=trend_df,
        anomaly_df=anomaly_df,
        forecast_df=future_df,
        forecast_metrics=forecast_metrics,
        generated_assets=generated_assets,
    )

    generated_assets["final_report"] = _rel(report_path, config.project_root)

    run_summary = {
        "source_mode": source_mode,
        "source_path": _rel(source_path, config.project_root),
        "clean_rows": int(len(clean_df)),
        "regions": int(clean_df["region"].nunique()),
        "anomaly_count": int(anomaly_df["anomaly_flag"].sum()),
        "forecast_metrics": forecast_metrics,
        "data_quality": quality_summary,
        "generated_assets": generated_assets,
    }

    summary_path = config.outputs_logs_dir / "run_summary.json"
    summary_path.write_text(json.dumps(run_summary, indent=2), encoding="utf-8")

    print("Pipeline completed successfully")
    print(f"Source mode: {source_mode}")
    print(f"Records processed: {len(clean_df)}")
    print(f"Anomalies detected: {run_summary['anomaly_count']}")
    print(f"Forecast MAE: {forecast_metrics['mae']}")
    print(f"Summary file: {_rel(summary_path, config.project_root)}")

    return run_summary
