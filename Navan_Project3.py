import warnings
import urllib3

# Suppress LibreSSL/OpenSSL incompatibility warning from urllib3 v2
warnings.filterwarnings("ignore", category=urllib3.exceptions.NotOpenSSLWarning)

import pandas as pd
import numpy as np
import requests

# ── FRED config ────────────────────────────────────────────────────────────────
FRED_API_KEY = '5a425e0b9a778c93a257c410bb51cf83'
FRED_BASE = 'https://api.stlouisfed.org/fred/series/observations'


def fetch_fred(series_id: str) -> pd.Series:
    """
    Fetch a FRED series using `requests` (urllib3-backed) instead of fredapi's
    stdlib urllib, which fails on macOS systems compiled against LibreSSL.
    Returns a DatetimeIndex float Series.
    """
    params = {
        'series_id': series_id,
        'api_key': FRED_API_KEY,
        'file_type': 'json',
    }
    r = requests.get(FRED_BASE, params=params)
    r.raise_for_status()
    obs = r.json().get('observations', [])
    s = pd.Series(
        {o['date']: float(o['value']) for o in obs if o['value'] != '.'},
        dtype=float,
    )
    s.index = pd.to_datetime(s.index)
    s.name = series_id
    return s


# ── Fetch FRED macro series ────────────────────────────────────────────────────
# Real GDP growth % (quarterly native)
gdp = fetch_fred('A191RL1Q225SBEA')

# Nominal Broad USD Index — DTWEXBGS was retired Dec-2019;
# DTWEXBGS replaced by DTWEXBGS (Goods & Services, daily) active series:
# Use DTWEXBGS (Nominal Broad, Goods only, active) as the current equivalent.
# If that also errors, fall back to RTWEXBGS (real broad, monthly).
usd_daily = fetch_fred('DTWEXBGS')  # active daily series (2006-present)
usd = usd_daily.resample('QS').mean()

# WTI Crude Oil spot price (daily -> quarterly)
oil_daily = fetch_fred('DCOILWTICO')
oil = oil_daily.resample('QS').mean()

# ── World Bank international arrivals (annual -> quarterly via interpolation) ──
url = ('https://api.worldbank.org/v2/country/WLD/indicator/ST.INT.ARVL'
       '?format=json&per_page=60&mrv=30')
resp = requests.get(url).json()
wb = pd.DataFrame(resp[1])[['date', 'value']].dropna()
wb['date'] = pd.to_datetime(wb['date'], format='%Y')
wb = wb.set_index('date').sort_index().asfreq('QS').interpolate('linear')

# ── Assemble panel ─────────────────────────────────────────────────────────────
df = pd.DataFrame({'gdp': gdp, 'usd': usd, 'oil': oil}).resample('QS').mean()
df = df.join(wb.rename(columns={'value': 'arrivals'})).dropna()

# Post-COVID dummy
df['post_covid'] = (df.index >= '2021-01-01').astype(int)

print(df.tail())

# ── SARIMAX model ──────────────────────────────────────────────────────────────
from statsmodels.tsa.statespace.sarimax import SARIMAX
import matplotlib.pyplot as plt

# Log-transform arrivals for stationarity
df['log_arrivals'] = np.log(df['arrivals'])

endog = df['log_arrivals']
exog = df[['gdp', 'usd', 'oil', 'post_covid']].shift(1).dropna()
endog = endog.loc[exog.index]

model = SARIMAX(endog, exog=exog, order=(1, 1, 1), seasonal_order=(1, 0, 1, 4))
res = model.fit(disp=False)
print(res.summary())

# ── 4-quarter scenario forecast ────────────────────────────────────────────────
scenarios = {
    'Baseline': {'gdp': 2.0, 'usd': 115, 'oil': 80, 'post_covid': 1},
    'Contraction': {'gdp': -1.0, 'usd': 120, 'oil': 100, 'post_covid': 1},
    'Recovery': {'gdp': 3.5, 'usd': 108, 'oil': 70, 'post_covid': 1},
}

fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(endog.index, np.exp(endog), color='#0F5F6E', label='Historical', linewidth=2)

colors = {'Baseline': '#2196F3', 'Contraction': '#E53935', 'Recovery': '#43A047'}
for name, vals in scenarios.items():
    fcast_exog = pd.DataFrame([vals] * 4, columns=['gdp', 'usd', 'oil', 'post_covid'])
    fcast = res.forecast(steps=4, exog=fcast_exog)
    ax.plot(fcast.index, np.exp(fcast), '--', color=colors[name], label=name, linewidth=1.8)

ax.set_title('International Business Travel Demand: 4-Quarter Scenario Forecast',
             fontsize=13, fontweight='bold')
ax.set_ylabel('Arrivals (millions)')
ax.legend()
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig('travel_forecast.png', dpi=150)
plt.show()