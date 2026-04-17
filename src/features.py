"""Feature engineering utilities."""

from __future__ import annotations

import numpy as np
import pandas as pd


def build_feature_table(monthly_df: pd.DataFrame) -> pd.DataFrame:
    """Build model-friendly time features from monthly data."""
    features = monthly_df.copy().sort_values(["region", "monthly_date"]).reset_index(drop=True)

    month_num = features["monthly_date"].dt.month.to_numpy()
    features["month_sin"] = np.sin(2 * np.pi * month_num / 12)
    features["month_cos"] = np.cos(2 * np.pi * month_num / 12)

    base_cols = ["avg_temp_c", "rainfall_mm", "humidity_pct"]
    for col in base_cols:
        features[f"{col}_lag1"] = features.groupby("region")[col].shift(1)
        features[f"{col}_lag12"] = features.groupby("region")[col].shift(12)

    features["temp_6m_std"] = features.groupby("region")["avg_temp_c"].transform(
        lambda s: s.rolling(window=6, min_periods=2).std()
    )
    features["rain_6m_std"] = features.groupby("region")["rainfall_mm"].transform(
        lambda s: s.rolling(window=6, min_periods=2).std()
    )

    for col in features.columns:
        if col.endswith(("lag1", "lag12", "_std")):
            features[col] = features.groupby("region")[col].transform(
                lambda s: s.bfill().ffill()
            )
            features[col] = features[col].fillna(features[col].median())

    return features
