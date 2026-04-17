"""Forecasting utilities for monthly temperature."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error


sns.set_theme(style="whitegrid")


def _design_matrix(time_index: np.ndarray, month_index: np.ndarray) -> np.ndarray:
    return np.column_stack(
        [
            time_index,
            np.sin(2 * np.pi * month_index / 12),
            np.cos(2 * np.pi * month_index / 12),
        ]
    )


def forecast_temperature(
    monthly_df: pd.DataFrame, forecast_horizon: int = 12, test_size: int = 24
) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Train a simple trend + seasonality model and forecast future months."""
    series_df = (
        monthly_df.groupby("monthly_date", as_index=False)["avg_temp_c"].mean().sort_values("monthly_date")
    )

    n_obs = len(series_df)
    if n_obs < 36:
        raise ValueError("Need at least 36 monthly observations for forecasting.")

    time_idx = np.arange(n_obs)
    month_idx = series_df["monthly_date"].dt.month.to_numpy()

    X = _design_matrix(time_idx, month_idx)
    y = series_df["avg_temp_c"].to_numpy()

    split_idx = max(12, n_obs - test_size)

    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]

    model = LinearRegression()
    model.fit(X_train, y_train)

    series_df["pred_temp_c"] = model.predict(X)
    series_df["split"] = np.where(series_df.index < split_idx, "train", "test")

    test_pred = model.predict(X_test)
    metrics = {
        "mae": round(float(mean_absolute_error(y_test, test_pred)), 4),
        "rmse": round(float(np.sqrt(mean_squared_error(y_test, test_pred))), 4),
        "train_size": int(len(y_train)),
        "test_size": int(len(y_test)),
    }

    last_date = series_df["monthly_date"].max()
    future_dates = pd.date_range(
        start=last_date + pd.offsets.MonthBegin(1), periods=forecast_horizon, freq="MS"
    )

    future_time_idx = np.arange(n_obs, n_obs + forecast_horizon)
    future_month_idx = future_dates.month.to_numpy()
    future_X = _design_matrix(future_time_idx, future_month_idx)
    future_pred = model.predict(future_X)

    future_df = pd.DataFrame(
        {
            "monthly_date": future_dates,
            "forecast_temp_c": future_pred.round(3),
        }
    )

    return series_df, future_df, metrics


def plot_forecast(
    history_df: pd.DataFrame, future_df: pd.DataFrame, output_path: Path
) -> Path:
    """Save forecast chart."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(13, 5))
    sns.lineplot(data=history_df, x="monthly_date", y="avg_temp_c", label="Actual")
    sns.lineplot(
        data=history_df,
        x="monthly_date",
        y="pred_temp_c",
        label="Model Fit",
        linestyle="--",
    )
    sns.lineplot(
        data=future_df,
        x="monthly_date",
        y="forecast_temp_c",
        label="Forecast",
        linewidth=2,
    )
    plt.title("Temperature Forecast (Trend + Seasonality Model)")
    plt.xlabel("Month")
    plt.ylabel("Temperature (C)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_path, dpi=140)
    plt.close()

    return output_path
