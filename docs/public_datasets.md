# Public Dataset Suggestions

You can replace synthetic data with any of these public datasets:

1. NOAA Global Historical Climatology Network Daily (GHCN-D)
2. NASA GISS Surface Temperature Analysis
3. Berkeley Earth Temperature Data
4. India Meteorological Department open reports (region dependent)
5. Kaggle climate datasets with temperature/rainfall columns

## Expected Minimum Columns

- `date`
- `region` (or station/city, then rename to region)
- `avg_temp_c`
- `rainfall_mm`
- `humidity_pct` (optional but recommended)

If your file uses different column names, update `src/preprocessing.py` alias mapping.
