# Climate Trend Analyzer

An industry-oriented, beginner-friendly Data Science project to analyze historical climate patterns and detect long-term trends, anomalies, and possible future behavior.

This repository is designed as **proof of work for placements/internships**.

## 1. Project Overview

Climate Trend Analyzer studies climate variables such as temperature, rainfall, and humidity across time and regions.

The project supports two modes:

- **Virtual Simulation Mode**: Generates realistic synthetic climate data with seasonal behavior, long-term warming, and anomaly events.
- **Public Dataset Mode**: Accepts your own CSV/XLSX dataset and runs the same analytics pipeline.

## 2. Problem Statement

Climate signals are complex and often hidden in noisy, multi-year data.

This project solves practical questions like:

- Is average temperature rising over years?
- Are rainfall patterns becoming unstable?
- Which months/regions are climate outliers?
- What can we expect in upcoming months?

## 3. Industry Relevance

Use cases:

- Environmental agencies: climate surveillance and anomaly alerts.
- Governments: policy planning for water, agriculture, and heat resilience.
- Smart cities: infrastructure stress planning.
- Research teams: trend and risk documentation.
- ESG/business teams: climate risk evidence for operational planning.

## 4. Tech Stack

- Python
- Pandas, NumPy
- Matplotlib, Seaborn, Plotly
- Scikit-learn (Isolation Forest, Linear Regression)
- Jupyter-compatible modular codebase
- Streamlit dashboard

## 5. Architecture

```text
[Data Source: Public CSV/Excel OR Synthetic Simulator]
						  |
						  v
			  [Data Loader Module]
						  |
						  v
		 [Cleaning + Preprocessing Module]
						  |
						  v
		[Monthly Aggregation + Feature Module]
			|             |               |
			v             v               v
		[EDA]      [Trend Analysis] [Anomaly Detection]
												  |
												  v
										 [Forecasting Module]
												  |
												  v
									 [Insights + Report Module]
												  |
												  v
				  [CSV Tables + Figures + Markdown Report + Dashboard]
```

## 6. Folder Structure

```text
Climate Trend Analyzer/
├── app/
│   └── streamlit_app.py
├── data/
│   ├── raw/
│   │   └── synthetic_climate_data.csv
│   └── processed/
│       ├── climate_daily_cleaned.csv
│       ├── climate_monthly.csv
│       └── climate_monthly_features.csv
├── docs/
│   ├── architecture.md
│   └── public_datasets.md
├── images/
│   └── .gitkeep
├── models/
│   └── .gitkeep
├── notebooks/
│   └── README.md
├── outputs/
│   ├── figures/
│   ├── logs/
│   └── tables/
├── reports/
│   └── generated/
├── src/
│   ├── anomaly_detection.py
│   ├── config.py
│   ├── data_generation.py
│   ├── data_loader.py
│   ├── eda.py
│   ├── features.py
│   ├── forecasting.py
│   ├── pipeline.py
│   ├── preprocessing.py
│   ├── reporting.py
│   └── trend_analysis.py
├── tests/
│   └── test_pipeline_smoke.py
├── .gitignore
├── LICENSE
├── main.py
├── README.md
└── requirements.txt
```

## 7. Installation

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate
pip install --upgrade pip
pip install -r requirements.txt
```

### Mac/Linux (bash/zsh)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## 8. Dataset Details

### Synthetic Simulation Dataset

Generated fields:

- `date`
- `region`
- `avg_temp_c`
- `rainfall_mm`
- `humidity_pct`
- `season`
- `is_simulated_anomaly`

Behavior encoded in simulation:

- seasonality (temperature and rainfall cycles)
- long-term warming trend
- random noise
- deliberate anomaly injection
- random missing values for realistic cleaning

### Public Dataset Mode

Use a CSV/XLSX containing at least:

- `date`
- `region`
- `avg_temp_c`
- `rainfall_mm`
- `humidity_pct` (recommended)

If column names differ, update alias mapping in `src/preprocessing.py`.

## 9. How To Run

### Run in simulation mode (default)

```bash
python main.py
```

### Run with public data file

```bash
python main.py --use-public-data --public-data-path data/raw/your_public_dataset.csv
```

### Advanced options

```bash
python main.py --start-date 2005-01-01 --end-date 2024-12-31 --forecast-horizon 18 --anomaly-contamination 0.04
```

### Run dashboard

```bash
streamlit run app/streamlit_app.py
```

### Run test

```bash
pytest -q
```

## 10. Simulation Workflow

1. Generate synthetic climate data with trend + seasonal patterns.
2. Clean missing/invalid values and standardize schema.
3. Aggregate daily records into monthly regional dataset.
4. Build lag/rolling/seasonal features.
5. Produce EDA charts.
6. Estimate annual trend rates by region.
7. Detect anomalies using z-score + Isolation Forest.
8. Forecast temperature using trend + seasonality regression.
9. Compile markdown report and run summary log.

## 11. Output Artifacts

Generated tables:

- `outputs/tables/trend_summary.csv`
- `outputs/tables/anomaly_summary.csv`
- `outputs/tables/monthly_with_anomalies.csv`
- `outputs/tables/temperature_forecast.csv`

Generated figures:

- `outputs/figures/temperature_trend.png`
- `outputs/figures/rainfall_trend.png`
- `outputs/figures/seasonal_pattern_temp.png`
- `outputs/figures/temperature_anomalies.png`
- `outputs/figures/rainfall_anomalies.png`
- `outputs/figures/temperature_forecast.png`
- `outputs/figures/yearly_temperature_trend.png`
- `outputs/figures/yearly_rainfall_trend.png`

Generated reports:

- `reports/generated/data_quality_summary.md`
- `reports/generated/climate_project_report.md`
- `outputs/logs/run_summary.json`

## 12. Sample Results (Simulation Run)

- Records processed: **45,660**
- Detected anomalies: **45**
- Forecast MAE: **0.1413**

## 13. Suggested Screenshot Section

Store proof images in `images/` and reference them in README:

- `images/dataset_preview.png`
- `images/preprocessing_missing_values.png`
- `images/temperature_trend.png`
- `images/rainfall_trend.png`
- `images/seasonal_pattern.png`
- `images/anomaly_detection.png`
- `images/forecast_plot.png`
- `images/dashboard_view.png`

Example markdown:

```markdown
![Temperature Trend](images/temperature_trend.png)
```

## 14. Future Improvements

- Region-wise comparative risk scoring
- City-level forecast models
- Satellite and reanalysis data integration
- Extreme event probability analysis
- Pollution-climate relationship modeling
- Automated weekly climate report generation
- API-driven live weather updates

## 15. Learning Outcomes

By completing this project, you demonstrate:

- End-to-end data pipeline engineering
- Climate time-series analytics
- Practical anomaly detection and forecasting
- Analytical storytelling via reports and dashboard
- Production-style project structuring for GitHub portfolio

## 16. Author

**Your Name**

- LinkedIn: add your profile link
- GitHub: add your profile link

If this project helped you, consider starring the repository.
