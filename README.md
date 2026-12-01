# What Drives the Treasury Yield Curve? A PCA Decomposition

Daily moves in U.S. Treasury yields across nine maturities look complicated, but a few factors drive almost all of them. This project uses principal component analysis (PCA) to recover those factors, interpret them, and see how they behaved around recessions and the 2022–23 Fed hiking cycle.

## Question

How many independent factors drive daily Treasury yield changes, what do they represent, and are they stable over time?

## Data

All from [FRED](https://fred.stlouisfed.org/), downloaded by `fetch_data.py` (no API key needed):

| Series | Description |
|---|---|
| DGS3MO … DGS30 | Daily constant-maturity Treasury yields: 3M, 6M, 1Y, 2Y, 3Y, 5Y, 7Y, 10Y, 30Y |
| DFF | Effective federal funds rate |
| USRECD | NBER recession indicator (daily) |

The analysis runs from January 2000, covering the 2001, 2008–09 and 2020 recessions. The Treasury did not issue 30-year bonds from 2002 to 2006; FRED fills those years with Treasury's estimated 30-year yield.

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

![Factor loadings](images/loadings.png)
*Level moves all maturities together; slope moves the short and long ends in opposite directions; curvature moves the 2Y "belly" against the ends.*

### The curve inverted for two years without a recession
The 10Y–3M spread stayed inverted from **October 2022 to December 2024** (low of −1.89 points), unlike the inversions before 2008 and 2020.

![10Y minus 3M spread](images/spread.png)
*Gray bands are NBER recessions.*

### The factors track real market events
The cumulative slope factor tracks the 10Y–3M spread (r = **0.93**). It jumps in 2008 and 2020 as the Fed cut short rates, and collapses in 2022–23 as hikes flattened the curve.

![Cumulative factors](images/cumulative_factors.png)

### 2022–23 was a bear flattener
Level rose sharply while slope fell: 3M yields went from 0.32% to 5.55% vs. 1.72% to 3.97% for the 10Y.

![Hiking cycle](images/hiking_cycle.png)

### Stability
Level is nearly identical across 2006–2016 and 2016–2026 (cosine similarity **0.99**); slope and curvature keep their shape but shift (**0.83**).

*(Add 2–3 key charts here: variance explained, factor loadings, cumulative factors.)*

## Limitations

- 30-year yields for 2002–2006 are Treasury estimates, not market yields, because the bond wasn't issued then.
- PCA is linear and assumes a constant covariance structure; volatility regimes (2008, 2020) shift it.
- Near-zero rates (2009–2015, 2020–2021) pinned the short end, muting short-maturity moves.
- Descriptive, not predictive: it explains how the curve moves, not where it will go.

## How to run

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python fetch_data.py
```

Then open `yield_curve_pca.ipynb` and run all cells.
