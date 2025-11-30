# BikeReg: Predicting Urban Bicycle Flow in Mannheim

**Course:** Data Mining @ University of Mannheim
**Team:** 10

## Project Overview
This project focuses on **Urban Traffic Management** and short-term forecasting (1-hour horizon) of bicycle traffic on the *Kurpfalzbrücke*. The goal is to support dynamic traffic signal strategies, such as "Green Wave" prioritization for cyclists.

By analyzing historical count data and weather patterns, we aim to minimize the Mean Absolute Error (MAE) of hourly predictions to enable proactive infrastructure adjustments.

## Data Sources
* **Eco-Counters:** Hourly bicycle counts from the City of Mannheim Open Data Portal (2017–2023).
* **Weather Data:** Historical temperature and precipitation aggregated via the DWD (Deutscher Wetterdienst) API.
* **Calendar Events:** Integration of public holidays and school holidays for Baden-Württemberg.

## Methodology
We implemented a robust preprocessing pipeline and benchmarked multiple modeling strategies using a **Rolling-Origin Cross-Validation** scheme to respect temporal causality:

1.  **Preprocessing:** Weather imputation, time-binning, and lag generation.
2.  **Baselines:** Historical Averages and Naive (Last Hour) lag.
3.  **Regression:** Linear and Polynomial models (Ridge/Lasso) with Bayesian Hyperparameter Optimization (Optuna).
4.  **Time-Series:** Autoregressive (AR) models based on daily and weekly cycles.
5.  **Ensembles:** Random Forest, XGBoost, LightGBM (Linear Trees), and CatBoost.

## Results
The **CatBoost** model achieved the best performance on the test set (Year 2023), successfully capturing non-linear dependencies and seasonal variations.

| Model | MAE (Count) | R² Score |
| :--- | :--- | :--- |
| **CatBoost** | **24.22** | **0.96** |
| LightGBM (Linear Tree) | 24.40 | 0.96 |
| Random Forest | 24.45 | 0.96 |
| Polynomial Ridge (d=3) | 26.70 | 0.95 |
| *Baseline (Last Hour)* | *52.29* | *0.83* |

Our optimized approach reduced the prediction error by **53.7%** compared to the naive baseline.

## Collaborators
* Ole Behre 
* Romeo Türemis
* Sarah Suleiman
* Nishit Suthar
* Manuel Wirth