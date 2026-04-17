"""CLI entry point for Climate Trend Analyzer."""

from __future__ import annotations

import argparse

from src.pipeline import run_pipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the Climate Trend Analyzer pipeline.")
    parser.add_argument(
        "--use-public-data",
        action="store_true",
        help="Use a public CSV/Excel file instead of synthetic simulation.",
    )
    parser.add_argument(
        "--public-data-path",
        type=str,
        default=None,
        help="Path to public climate dataset file (CSV/XLSX).",
    )
    parser.add_argument(
        "--start-date",
        type=str,
        default="2000-01-01",
        help="Simulation start date (YYYY-MM-DD).",
    )
    parser.add_argument(
        "--end-date",
        type=str,
        default="2024-12-31",
        help="Simulation end date (YYYY-MM-DD).",
    )
    parser.add_argument(
        "--forecast-horizon",
        type=int,
        default=12,
        help="Number of months to forecast.",
    )
    parser.add_argument(
        "--anomaly-contamination",
        type=float,
        default=0.03,
        help="Expected anomaly proportion for Isolation Forest.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for simulation reproducibility.",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run_pipeline(
        use_public_data=args.use_public_data,
        public_data_path=args.public_data_path,
        start_date=args.start_date,
        end_date=args.end_date,
        forecast_horizon=args.forecast_horizon,
        anomaly_contamination=args.anomaly_contamination,
        seed=args.seed,
    )
