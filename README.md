# What Drives the Treasury Yield Curve, and Can It Predict Recessions?

Two connected analyses of U.S. Treasury yields, all built on public FRED data:

1. **[A PCA decomposition](#question)** (`yield_curve_pca.ipynb`): daily moves across nine maturities look complicated, but a few factors drive almost all of them. PCA recovers those factors, interprets them, and shows how they behaved around recessions and the 2022–23 Fed hiking cycle.
2. **[A recession forecasting model](#can-ml-beat-the-yield-curve-at-predicting-recessions-not-really-and-heres-why)** (`recession_model.ipynb`): a walk-forward test of whether the yield curve, with or without machine learning, can predict a recession 12 months ahead.

## Repository layout

```
yield-curve-pca/
├── README.md                 # This file: question, method and results for both parts
├── requirements.txt          # Python packages
├── fetch_data.py             # Part 1 data: daily yields, fed funds, recession flag → data/yields.csv, data/context.csv
├── yield_curve_pca.ipynb     # Part 1 analysis: PCA on daily yield changes
├── fetch_monthly.py          # Part 2 data: monthly yields and macro series → data/monthly.csv
├── recession_model.ipynb     # Part 2 analysis: walk-forward recession model
├── data/                     # Downloaded FRED CSVs (re-created by the fetch scripts)
└── figures/                  # Charts saved by the notebooks and embedded below
```

### How to read it

1. **Start here.** Each part's *Results* section below gives the findings and key charts in a few minutes.
2. **Part 1: `yield_curve_pca.ipynb`.** Read top to bottom. Each step has a short markdown explanation before the code: cleaning, exploring the curve, PCA, interpreting the factors, factor history, the 2022–23 hiking cycle, and a stability check. It ends with findings and limitations.
3. **Part 2: `recession_model.ipynb`.** Builds on Part 1's ideas. Read it in this order:
   - features and label;
   - the **leakage checks**, which prove no feature uses future data;
   - the walk-forward loop with purging;
   - evaluation (AUC, Brier score, per-recession warnings);
   - the 2020 and 2022–24 case studies;
   - feature importance and findings.
4. **The fetch scripts** are short and only download data. Read them if you want to see where each series comes from. `fetch_monthly.py` reuses the download function in `fetch_data.py`.

To reproduce everything from scratch, see [How to run](#how-to-run) at the end.

## Question

How many independent factors drive daily Treasury yield changes, what do they represent, and are they stable over time?

## Data

All from [FRED](https://fred.stlouisfed.org/), downloaded by `fetch_data.py` (no API key needed):

| Series | Description |
|---|---|
| DGS3MO … DGS30 | Daily constant-maturity Treasury yields: 3M, 6M, 1Y, 2Y, 3Y, 5Y, 7Y, 10Y, 30Y |
| DFF | Effective federal funds rate |
| USRECD | NBER recession indicator (daily) |

The analysis runs from March 2006 to November 2026 (5,191 trading days), covering the 2008–09 and 2020 recessions. It starts in 2006 because the Treasury did not issue 30-year bonds from 2002 to 2006: FRED fills those years with Treasury estimates, so starting in 2006 keeps every yield in the sample a market yield.

## Method

1. Clean the data (drop holidays)
2. Compute daily yield changes in basis points
3. Run PCA on the covariance of daily changes
4. Interpret the first three components as level, slope, and curvature
5. Track cumulative factor moves over time and during the 2022–23 hiking cycle
6. Check stability by refitting PCA on two halves of the sample

## Results

- The first three components explain **95.3%** of daily yield-change variance (level alone: **75.3%**).
- The cumulative slope factor tracks the 10Y–3M spread with a correlation of **0.93**.
- The 2022–23 hiking cycle was a **bear flattener**: the level factor rose sharply while the slope factor fell (3M yields rose from 0.32% to 5.55% vs. 1.72% to 3.97% for the 10Y), inverting the curve.
- The level factor is highly stable across 2006–2016 and 2016–2026 (cosine similarity **0.99**); slope and curvature keep their shape but shift (**0.83** each), reflecting changes in the rate environment.
- The 10Y–3M spread stayed inverted from **October 2022 to December 2024** (low of **−1.89 points**, June 2023) without a recession following, unlike the inversions before 2008 and 2020.

### Three factors explain 95% of daily yield moves
Level, slope, and curvature together explain **95.3%** of the variance in daily Treasury yield changes (level alone: 75.3%).

![Factor loadings](figures/factor_loadings.png)

*Level moves all maturities together; slope moves the short and long ends in opposite directions; curvature moves the 2Y "belly" against the ends.*

### The curve inverted for two years without a recession
The 10Y–3M spread stayed inverted from **October 2022 to December 2024** (low of −1.89 points), unlike the inversions before 2008 and 2020. It dipped briefly below zero again several times in 2025, but never deeper than −0.27.

![10Y minus 3M spread](figures/spread.png)

*Gray bands are NBER recessions.*

### The factors track real market events
The cumulative slope factor tracks the 10Y–3M spread (r = **0.93**). It jumps in 2008 and 2020 as the Fed cut short rates, and collapses in 2022–23 as hikes flattened the curve.

![Cumulative factors](figures/cumulative_factors.png)

### 2022–23 was a bear flattener
Level rose sharply while slope fell: 3M yields went from 0.32% to 5.55% vs. 1.72% to 3.97% for the 10Y.

![Hiking cycle](figures/hiking_cycle.png)

### Stability
Level is nearly identical across 2006–2016 and 2016–2026 (cosine similarity **0.99**); slope and curvature keep their shape but shift (**0.83**).

## Limitations

- Starting in 2006 (to avoid the estimated 2002–06 30-year yields) leaves out the 2001 recession.
- PCA is linear and assumes a constant covariance structure; volatility regimes (2008, 2020) shift it.
- Near-zero rates (2009–2015, 2020–2021) pinned the short end, muting short-maturity moves.
- Descriptive, not predictive: it explains how the curve moves, not where it will go.

---

# Can ML Beat the Yield Curve at Predicting Recessions? Not Really, and Here's Why

The PCA above is descriptive. This follow-up asks a predictive question: using only information available each month, how well can the yield curve predict whether the U.S. will be in a recession **12 months later**, and does machine learning beat the classic one-variable model? The setup matches the New York Fed's well-known recession model.

## Data and design

- **Data (monthly, FRED, July 1969 – October 2026):** Treasury yields `TB3MS`, `GS1`, `GS3`, `GS5`, `GS7`, `GS10`; NBER recession flag `USREC`; `FEDFUNDS`, `UNRATE`, `CPIAUCSL`. Downloaded by `fetch_monthly.py`.
- **Target:** 1 if the U.S. is in recession in month *t*+12.
- **Features known at month *t*:**
  - 10Y–3M spread, its 6- and 12-month change, and its lowest value in the past 12 months.
  - Level, slope and curvature from a PCA refit inside each training window. Unlike the daily PCA above, which uses yield *changes* to study how the curve moves, this PCA uses yield *levels*, because recession risk depends on the curve's current shape.
  - Fed funds rate and its 12-month change.
  - Unemployment and a Sahm-rule gap, lagged one month for release timing.
  - Year-over-year CPI inflation, lagged one month.
- **Models:** an inversion rule (no ML), logistic regression on the spread (the NY Fed approach), logistic regression on all features, and shallow gradient boosting.
- **No look-ahead:**
  - **Walk-forward test:** train on everything up to year *N*, predict year *N*+1, roll forward. This gives out-of-sample forecasts for 1988–2026.
  - **Purging:** the last 12 months of each training window are dropped, because their labels weren't known yet.
  - **Automated checks:** the notebook fails if any feature uses future data.

## Results

Out-of-sample forecasts, January 1988 – October 2025 (454 months, 4 recessions):

| Model | ROC AUC | Brier score | False alarms (30% line) |
|---|---|---|---|
| Inversion rule | **0.80** | 0.200 | 1 |
| Logistic (spread) | 0.76 | **0.082** | 1 |
| Logistic (all features) | 0.68 | 0.116 | 4 |
| Gradient boosting | 0.71 | 0.107 | 6 |
| *Always predict the base rate* | – | 0.079 | – |

- **The simple models were hard to beat.** Extra features and gradient boosting lowered AUC and multiplied false alarms. With only 8 recessions to learn from, more flexible models found patterns that didn't repeat.
- **Every model warned before all four recessions.** The spread-only model gave 14, 8, 17 and 10 months of warning before 1990, 2001, 2008 and 2020. The 2020 warning came from the 2019 inversion, not any knowledge of a pandemic.
- **2022–24 was a confident miss.** All models peaked at 75–89% in spring 2023, and no recession followed. That single episode takes the spread model's Brier score from 0.068 (better than the base rate) on forecasts to 2021, to 0.082 (slightly worse) on the full sample.
- **Live forecast:** with the spread back near +1 point, the models put the chance of recession in October 2027 at 5–10%.

![Out-of-sample recession probabilities](figures/recession_probability.png)

*Each probability is plotted at the month it predicts, so a good model rises inside the gray recession bands.*

![2022–24 false alarm](figures/false_alarm_2023.png)

*The deepest inversion since the early 1980s and the fastest hikes in decades drove the forecasts up. The labor market softened (the Sahm gap briefly hit 0.57 in September 2024) but no recession followed.*

![ROC curves](figures/roc_curves.png)

## Limitations

- Only 8 recessions in the full sample and 4 in the test period, so metrics are noisy and one episode can swing them.
- NBER announces recessions months after they start, so in real time training labels arrive later than this test assumes.
- Unemployment and CPI are today's revised values, not as first published (ALFRED vintages would fix this).
- Hyperparameters were fixed in advance, not tuned, to avoid fitting the test period.

## How to run

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python fetch_data.py             # daily data for the PCA
python fetch_monthly.py          # monthly data for the recession model
```

Then open `yield_curve_pca.ipynb` and `recession_model.ipynb` and run all cells.
