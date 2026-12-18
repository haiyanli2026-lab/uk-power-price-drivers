# What drives the GB wholesale power price?

**Live dashboard:** https://uk-power-price-drivers.streamlit.app/

An analysis of daily GB wholesale power prices (Jan 2025 to Nov 2026) against their fundamental drivers: gas, wind, solar and demand. Built with free public data.

## Key findings
- **Gas sets the price.** Gas fuel cost alone explains ~56% of daily price variation (r = 0.75). Its regression coefficient is 0.92, close to the 1.0 expected if gas plants pass fuel costs straight through.
- **Wind cuts prices.** Every extra 1 GW of wind lowers the daily price by ~£3.3/MWh, holding gas and demand constant.
- **Residual demand (demand minus wind) is the best single volume signal** (r = 0.58), stronger than demand (0.35) or wind (-0.37) alone.
- **Weekdays cost ~£15.6/MWh more than weekends.** About half of that gap is explained by lower weekend demand.
- **A four-driver model explains 79% of daily price movement** (R² = 0.79).
- **Scarcity is non-linear.** On 8 Jan 2025 the price averaged £336/MWh against a gas fuel cost of £84, with residual demand in the top 1% of days. The linear model under-predicted it by around £190, showing that prices spike sharply once the system is tight.

## Data sources
| Data | Source |
|---|---|
| Half-hourly market index price (APX) | Elexon Insights API |
| Wind and solar generation | Elexon Insights API |
| Demand outturn | Elexon Insights API |
| Daily gas System Average Price | ONS |

Note: the price is Elexon's Market Index Price, a widely used proxy for short-term GB wholesale prices, not the official day-ahead auction price.

## Method
1. `02_power_prices.ipynb`: download half-hourly prices, remove zero-volume periods and partial days, aggregate to daily.
2. `03_and_04_drivers.ipynb`: download and clean gas, wind, solar and demand data; build a master daily table with residual demand and spark spread.
3. `05_analysis.ipynb`: correlation, OLS regression (price ~ gas fuel cost + wind + demand + weekend), identification of "surprise" days.
4. `app.py`: interactive Streamlit dashboard with a scenario tool.

## Limitations and next steps
- Carbon (UK ETS) price not yet included as a separate driver.
- Linear model misses scarcity events; a non-linear term for system tightness would improve it.
- Interconnector flows and nuclear availability are not modelled.

## Run it locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

**Tools:** Python, pandas, statsmodels, Plotly, Streamlit
