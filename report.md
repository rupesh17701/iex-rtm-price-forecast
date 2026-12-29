# Indian RTM MCP Forecasting - Final Report

## Objective
Forecast the IEX Real-Time Market clearing price for the next 15-minute blocks,
using only information available before bidding closes.

## Data
160,702 intervals from 2022-04-01 to 2026-10-30.
Two intervals on 17 July 2024 are missing and were not filled.

## Method
- 20 features: last known prices, seasonal lags, rolling statistics, last known bids, calendar.
- MCV and Final Scheduled Volume are excluded because they are auction outcomes.
- Training and validation to 31 March 2026. Test from 1 April to 30 October 2026.
- Model chosen on validation MAE before the test period was used.

## Test results
                             MAE     RMSE  WAPE_%  MAE_Better_than_Naive_%
Naive (last known)        518.13  1104.03   10.41                     0.00
Seasonal Naive (1 day)   1110.77  1995.22   22.31                  -114.38
Seasonal Naive (7 days)  1968.66  3073.50   39.55                  -279.95
Linear Regression         629.02   992.21   12.64                   -21.40
Random Forest             478.60   876.66    9.61                     7.63
XGBoost                   464.20   829.65    9.32                    10.41
LightGBM                  435.31   857.40    8.74                    15.98

Selected model: LightGBM. MAE 435 Rs/MWh against 518 for Naive
(16.0% better). WAPE 8.7%.

## Price spikes (MCP of Rs 9,000/MWh or more)
Recall 91.8%, precision 97.6%.
Only 11.0% of spike starts were caught by the price model. See the improvement section below.

## Next auction forecast (Rs/MWh)
                     Last_Known_MCP  Forecast_MCP   Low_80  High_80  Forecast_Rs_per_kWh
Delivery_Start                                                                          
2026-10-31 00:00:00         3370.72       3569.19  3066.05  4092.61                 3.57
2026-10-31 00:15:00         3370.72       3545.32  3042.18  4068.74                 3.55

## Limitations
- Assumes the previous auction's prices are known before bidding closes.
- No demand, weather, solar, wind, outage or day-ahead price data.
- The likely range is approximate and based on past errors.
- Market behaviour changed sharply in 2026, so the model needs regular retraining.

## Improvement: spike-start warning model
A separate classifier warns when a normal price may jump to a spike.
Warning threshold: 0.20, chosen on validation data.

                        Warnings  Caught  Recall_%  Precision_%  F1_%  False_Alarms_per_Day
Price model (LightGBM)      44.0    40.0      11.0         90.9  19.7                   0.0
Same as yesterday         1112.0   177.0      48.8         15.9  24.0                   4.4
Spike-start model          525.0   251.0      69.1         47.8  56.5                   1.3

It catches 69.1% of spike starts with 47.8% precision,
about 1.3 false alarms per day. The test period had been examined
before this model was designed, so newer data is needed for a stricter check.

Next auction spike-start probability (%):
Delivery_Start
2026-10-31 00:00:00    0.04
2026-10-31 00:15:00    0.04
Freq: 15min
