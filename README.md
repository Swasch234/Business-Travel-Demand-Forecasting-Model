# International Business Travel Demand Forecasting

A macroeconomic time-series model that forecasts international travel arrivals using FRED economic indicators and a SARIMAX framework with multi-scenario projections.

---

## Overview

This project builds a quarterly forecasting model for global international travel arrivals by combining macroeconomic signals from the Federal Reserve Economic Data (FRED) API with World Bank tourism statistics. It fits a SARIMAX model and generates a 4-quarter ahead forecast across three economic scenarios: Baseline, Contraction, and Recovery.

---

## Features

- Fetches live macroeconomic data from the **FRED API** (GDP growth, USD index, WTI crude oil)
- Pulls international arrivals data from the **World Bank API**
- Interpolates annual arrivals data to quarterly frequency
- Fits a **SARIMAX(1,1,1)(1,0,1)[4]** model with exogenous regressors
- Generates scenario-based 4-quarter forecasts
- Outputs a publication-quality forecast chart saved as `travel_forecast.png`

---

## Data Sources

| Variable | Source | FRED Series ID | Frequency |
|---|---|---|---|
| Real GDP Growth (%) | FRED | `A191RL1Q225SBEA` | Quarterly |
| Nominal Broad USD Index | FRED | `DTWEXBGS` | Daily → Quarterly |
| WTI Crude Oil Price ($/bbl) | FRED | `DCOILWTICO` | Daily → Quarterly |
| International Arrivals | World Bank | `ST.INT.ARVL` | Annual → Quarterly |

Daily series are resampled to quarterly means. Annual World Bank data is interpolated linearly to quarterly frequency.

---

## Model

**SARIMAX(1, 1, 1) × (1, 0, 1, 4)**

- **Endogenous variable:** Log-transformed international arrivals (`log_arrivals`)
- **Exogenous regressors (lagged 1 quarter):**
  - Real GDP growth rate
  - Nominal broad USD index
  - WTI crude oil price
  - Post-COVID binary dummy (1 from Q1 2021 onward)

---

## Forecast Scenarios

| Scenario | GDP Growth | USD Index | Oil Price ($/bbl) |
|---|---|---|---|
| Baseline | 2.0% | 115 | $80 |
| Contraction | -1.0% | 120 | $100 |
| Recovery | 3.5% | 108 | $70 |

All scenarios assume `post_covid = 1` (post-pandemic recovery period).

---

## Output

- **Console:** Tail of the assembled panel and full `SARIMAX` model summary
- **`travel_forecast.png`:** Line chart showing historical arrivals and the three scenario forecasts over the next 4 quarters

---

## Requirements

Install dependencies with:

```bash
pip install pandas numpy requests statsmodels matplotlib urllib3
```

| Package | Purpose |
|---|---|
| `pandas` | Data wrangling and resampling |
| `numpy` | Log transforms and array ops |
| `requests` | HTTP calls to FRED and World Bank APIs |
| `statsmodels` | SARIMAX model fitting and forecasting |
| `matplotlib` | Chart generation |
| `urllib3` | HTTP transport (warning suppressed for LibreSSL) |

---

## Configuration

Set your FRED API key at the top of the script:

```python
FRED_API_KEY = 'your_api_key_here'
```

A free API key can be obtained at [https://fred.stlouisfed.org/docs/api/api_key.html](https://fred.stlouisfed.org/docs/api/api_key.html).

---

## Usage

```bash
python Navan_Project3.py
```

The script will fetch all data, fit the model, print the summary, and save `travel_forecast.png` in the working directory.

---

## Notes

- The LibreSSL/OpenSSL incompatibility warning from `urllib3 v2` is suppressed at startup — this is a known macOS issue and does not affect functionality.
- The FRED series `DTWEXBGS` (Nominal Broad USD Index, Goods & Services) replaced the retired `DTWEXBGS` series and is available from 2006 onward.
- World Bank arrivals data is annual; linear interpolation is used to generate quarterly estimates.
