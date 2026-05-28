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
- Generates scenario-based 4-quarter point forecasts
- Outputs a publication-quality forecast chart saved as `travel_forecast.png`

---

## Data Sources

| Variable | Source | Series ID | Native Frequency | As Used |
|---|---|---|---|---|
| Real GDP Growth (%) | FRED | `A191RL1Q225SBEA` | Quarterly | Quarterly |
| Nominal Broad USD Index | FRED | `DTWEXBGS` | Daily | Quarterly mean |
| WTI Crude Oil Price ($/bbl) | FRED | `DCOILWTICO` | Daily | Quarterly mean |
| International Arrivals | World Bank | `ST.INT.ARVL` | Annual | Quarterly (interpolated) |

Daily FRED series are resampled to quarter-start (`QS`) averages. Annual World Bank arrivals are linearly interpolated to quarterly frequency.

> **Data range note:** The World Bank `ST.INT.ARVL` series typically lags publication by 1–2 years. As a result, the historical data used in modeling and displayed in the chart ends around 2019–2020, even when the script is run today. The COVID-era collapse in travel (2020–2021) is therefore **absent from the historical line** — this is a data availability limitation, not a bug.

> **Arrivals unit:** The World Bank series reports total international arrivals as a raw count. Values in the chart and model are in the **billions** (e.g., ~2.4 billion in 2019), not millions. The y-axis label in the chart reads "Arrivals (millions)" — this is a known labeling error in the current script version and should be read as "Arrivals (absolute count, ~billions)".

---

## Model

**SARIMAX(1, 1, 1) × (1, 0, 1, 4)**

- **Endogenous variable:** Log-transformed international arrivals (`log_arrivals`)
- **Exogenous regressors (lagged 1 quarter):**
  - Real GDP growth rate
  - Nominal broad USD index
  - WTI crude oil price
  - Post-COVID binary dummy (= 1 from Q1 2021 onward)
- **Forecast type:** Point estimates only — no prediction intervals are plotted

The log transformation is applied to arrivals before modeling to improve stationarity and ensure forecasts remain positive when exponentiated back to levels.

---

## Forecast Scenarios

All scenarios project 4 quarters ahead from the last available data point and assume `post_covid = 1` (post-pandemic recovery period). Exogenous values are held constant across all four forecast quarters within each scenario.

| Scenario | GDP Growth | USD Index | Oil Price ($/bbl) | Color |
|---|---|---|---|---|
| Baseline | 2.0% | 115 | $80 | Blue |
| Contraction | -1.0% | 120 | $100 | Red |
| Recovery | 3.5% | 108 | $70 | Green |

> **Scenario spread:** Because the forecast horizon is only 4 quarters and the exogenous regressors enter with a 1-quarter lag, the three scenario lines will appear very close together on the chart relative to the scale of the historical series. This is expected behavior, not a rendering issue — the model's short horizon limits scenario divergence.

---

## Output

### Console
- Tail of the assembled quarterly panel (to verify alignment)
- Full `SARIMAX` model summary including coefficients, standard errors, and information criteria

### `travel_forecast.png`

A line chart showing historical international arrivals and three scenario forecasts over the next 4 quarters.

**Reading the chart:**

- **X-axis:** Date (quarterly)
- **Y-axis:** Total international arrivals (raw count, in the billions)
- **Solid teal line:** Historical arrivals from the World Bank (approximately 2006–2019)
- **Dashed lines:** 4-quarter point forecasts under each scenario (Baseline = blue, Contraction = red, Recovery = green)
- The forecast lines begin immediately after the last historical data point and will appear tightly clustered due to the short horizon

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

No World Bank API key is required.

---

## Usage

```bash
python Navan_Project3.py
```

The script fetches all data, fits the model, prints the summary, and saves `travel_forecast.png` in the working directory.

> **Expected runtime:** approximately 1–3 minutes depending on connection speed and World Bank API response time.

---

## Project Structure

```
.
├── Navan_Project3.py          # Main script
├── README_Project3.md         # This file
└── travel_forecast.png        # Forecast chart (auto-created on first run)
```

> **Note on `travel_forecast_input.db`:** A SQLite database file may appear alongside this project, but it is **not read or written by `Navan_Project3.py`**. All data is fetched live from the FRED and World Bank APIs at runtime. If the DB file exists, it was produced by a separate process and is not required to run this script.

---

## Known Issues & Limitations

| Issue | Detail |
|---|---|
| Y-axis label | The chart displays "Arrivals (millions)" but the unit is raw count (~billions). To fix: change `ax.set_ylabel('Arrivals (millions)')` to `ax.set_ylabel('Arrivals (billions)')` in the script. |
| COVID gap | The 2020–2021 travel collapse is absent from the historical line due to World Bank data lag — this is a data availability limitation. |
| No prediction intervals | The forecast shows point estimates only. Uncertainty bands are not currently plotted. |
| Scenario convergence | All three scenario lines cluster tightly over the 4-quarter horizon. A longer horizon (8–12 quarters) would produce more visually distinct paths. |
| LibreSSL warning | A `urllib3` OpenSSL incompatibility warning is suppressed at startup on macOS systems compiled against LibreSSL. This does not affect functionality. |
