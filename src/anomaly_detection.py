"""Anomaly detection methods for climate series."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler


sns.set_theme(style="whitegrid")


def _zscore_by_region(df: pd.DataFrame, column: str) -> pd.Series:
    return df.groupby("region")[column].transform(
        lambda s: (s - s.mean()) / (s.std(ddof=0) + 1e-6)
    )


def detect_anomalies(feature_df: pd.DataFrame, contamination: float = 0.03) -> pd.DataFrame:
    """Detect anomalies using rule-based z-score and Isolation Forest."""
    data = feature_df.copy().sort_values(["region", "monthly_date"]).reset_index(drop=True)

    data["z_temp"] = _zscore_by_region(data, "avg_temp_c")
    data["z_rain"] = _zscore_by_region(data, "rainfall_mm")
    data["z_humidity"] = _zscore_by_region(data, "humidity_pct")

    data["rule_anomaly"] = (
        data["z_temp"].abs() > 2.8
    ) | (data["z_rain"].abs() > 2.8) | (data["z_humidity"].abs() > 2.8)

    model_cols = ["avg_temp_c", "rainfall_mm", "humidity_pct", "temp_3m_ma", "rain_3m_ma"]
    scaler = StandardScaler()
    scaled = scaler.fit_transform(data[model_cols])

    contamination = min(max(contamination, 0.001), 0.2)
    iso = IsolationForest(contamination=contamination, random_state=42)
    pred = iso.fit_predict(scaled)

    data["iso_anomaly"] = pred == -1
    data["anomaly_score"] = -iso.decision_function(scaled)
    data["anomaly_flag"] = data["rule_anomaly"] | data["iso_anomaly"]

    reason = np.where(
        data["z_temp"].abs() >= data["z_rain"].abs(),
        "Temperature spike/dip",
        "Rainfall spike/dip",
    )
    reason = np.where(data["z_humidity"].abs() > 3.0, "Humidity outlier", reason)
    data["anomaly_reason"] = reason

    return data


def save_anomaly_outputs(
    anomaly_df: pd.DataFrame, tables_dir: Path, figures_dir: Path
) -> dict[str, Path]:
    """Save anomaly tables and visualization."""
    tables_dir.mkdir(parents=True, exist_ok=True)
    figures_dir.mkdir(parents=True, exist_ok=True)

    outputs: dict[str, Path] = {}

    full_path = tables_dir / "monthly_with_anomalies.csv"
    anomaly_df.to_csv(full_path, index=False)
    outputs["monthly_with_anomalies"] = full_path

    anomalies_only = anomaly_df[anomaly_df["anomaly_flag"]].sort_values(
        "anomaly_score", ascending=False
    )
    top_path = tables_dir / "anomaly_summary.csv"
    anomalies_only.to_csv(top_path, index=False)
    outputs["anomaly_summary"] = top_path

    plt.figure(figsize=(13, 5))
    sns.lineplot(data=anomaly_df, x="monthly_date", y="avg_temp_c", color="steelblue", alpha=0.65)
    plt.scatter(
        anomalies_only["monthly_date"],
        anomalies_only["avg_temp_c"],
        color="red",
        s=22,
        label="Anomalies",
    )
    plt.title("Temperature Anomaly Detection")
    plt.xlabel("Month")
    plt.ylabel("Temperature (C)")
    plt.legend()
    plt.tight_layout()
    temp_anom_fig = figures_dir / "temperature_anomalies.png"
    plt.savefig(temp_anom_fig, dpi=140)
    plt.close()
    outputs["temperature_anomalies"] = temp_anom_fig

    plt.figure(figsize=(13, 5))
    sns.lineplot(data=anomaly_df, x="monthly_date", y="rainfall_mm", color="teal", alpha=0.65)
    plt.scatter(
        anomalies_only["monthly_date"],
        anomalies_only["rainfall_mm"],
        color="darkorange",
        s=22,
        label="Anomalies",
    )
    plt.title("Rainfall Anomaly Detection")
    plt.xlabel("Month")
    plt.ylabel("Rainfall (mm)")
    plt.legend()
    plt.tight_layout()
    rain_anom_fig = figures_dir / "rainfall_anomalies.png"
    plt.savefig(rain_anom_fig, dpi=140)
    plt.close()
    outputs["rainfall_anomalies"] = rain_anom_fig

    return outputs
