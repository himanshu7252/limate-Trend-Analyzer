"""Basic smoke test for project core modules."""

from src.data_generation import SimulationConfig, generate_synthetic_climate_data
from src.features import build_feature_table
from src.preprocessing import clean_climate_data, create_monthly_aggregate


def test_smoke_pipeline_components() -> None:
    config = SimulationConfig(
        start_date="2021-01-01",
        end_date="2022-12-31",
        regions=("North", "South"),
        seed=11,
    )
    raw = generate_synthetic_climate_data(config)
    cleaned = clean_climate_data(raw)
    monthly = create_monthly_aggregate(cleaned)
    features = build_feature_table(monthly)

    assert not cleaned.empty
    assert not monthly.empty
    assert not features.empty
    assert {"month_sin", "month_cos", "avg_temp_c_lag1"}.issubset(features.columns)
