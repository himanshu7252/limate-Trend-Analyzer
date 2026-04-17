# Climate Trend Analyzer Architecture

## Block Diagram (Text)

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
                 [Outputs: CSV tables, plots, markdown report]
                                      |
                                      v
                       [Streamlit Dashboard for showcase]
```

## Data Flow Summary

1. Dataset comes from either a public file or synthetic simulation.
2. Raw data is normalized to a fixed schema: date, region, temperature, rainfall, humidity.
3. Missing and invalid values are handled, and time fields are engineered.
4. Daily data is converted to monthly regional aggregates.
5. EDA visualizations are generated for climate behavior understanding.
6. Trend module computes annual direction and change rates.
7. Anomaly module flags unusual climate events with z-score + Isolation Forest.
8. Forecasting module estimates near-future temperature trajectory.
9. Reporting module compiles metrics, anomalies, and trend summary for decision-ready output.
