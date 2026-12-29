# Indian Real-Time Market (RTM) Price Forecasting

Forecasts the IEX Real-Time Market Clearing Price (MCP) for the next 15-minute blocks, and warns when prices may jump to a spike.

## Key points
- 160,702 intervals of 15 minutes, April 2022 to October 2026
- Uses only information assumed to be known before bidding closes
- Data is split by time. The test period is April to October 2026

## Price forecast results (test period)

| Model | MAE (Rs/MWh) | RMSE (Rs/MWh) | WAPE % | MAE better than Naive % |
|---|---|---|---|---|
| Naive (last known price) | 518.1 | 1,104.0 | 10.4 | 0.0 |
| Seasonal Naive (1 day) | 1,110.8 | 1,995.2 | 22.3 | -114.4 |
| Seasonal Naive (7 days) | 1,968.7 | 3,073.5 | 39.5 | -280.0 |
| Linear Regression | 629.0 | 992.2 | 12.6 | -21.4 |
| Random Forest | 478.6 | 876.7 | 9.6 | 7.6 |
| XGBoost | 464.2 | 829.6 | 9.3 | 10.4 |
| **LightGBM (selected)** | **435.3** | **857.4** | **8.7** | **16.0** |

## Spike-start warnings (test period, 363 actual starts)

| Method | Warnings | Caught | Recall % | Precision % | F1 % | False alarms per day |
|---|---|---|---|---|---|---|
| Price model (LightGBM) | 44 | 40 | 11.0 | 90.9 | 19.7 | 0.0 |
| Same as yesterday | 1,112 | 177 | 48.8 | 15.9 | 24.0 | 4.4 |
| **Spike-start model** | **525** | **251** | **69.1** | **47.8** | **56.5** | **1.3** |

## Why there is no plain 15-minute lag
Each RTM auction sets prices for two 15-minute blocks together. For the second block, the price 15 minutes earlier comes from the same auction and is not yet known. This project uses the last price known before bidding closes.

## Files
- app.py: Streamlit dashboard showing saved results
- report.md: full project report
- rtm_forcasting.ipynb: full notebook. Running it with the IEX data file recreates the trained models, which are not stored here
- CSV files: forecasts and result tables

## Run the dashboard
1. pip install -r requirements.txt
2. streamlit run app.py

## Limitations
- No demand, weather, solar, wind, outage or day-ahead price data
- About half of the spike-start warnings are false alarms
- The spike-start model was designed after the test period had been examined, so newer data is needed for a stricter check
- The dashboard does not show live prices
