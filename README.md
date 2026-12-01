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

The analysis starts in March 2006 because the Treasury did not issue 30-year bonds from 2002 to 2006.

## Method

1. Clean the data (drop holidays, handle the 30-year gap)
2. Compute daily yield changes in basis points
3. Run PCA on the covariance of daily changes
4. Interpret the first three components as level, slope, and curvature
5. Track cumulative factor moves over time and during the 2022–23 hiking cycle
6. Check stability by refitting PCA on two halves of the sample

## Results

*Fill in from your notebook output.*

- The first three components explain **___%** of daily yield-change variance (level alone: **___%**).
- The cumulative slope factor tracks the 10Y–3M spread with a correlation of **___**.
- During the 2022–23 hiking cycle, the **___** factor carried most of the move.
- Loading shapes are stable across sub-periods (cosine similarity **___**).

*(Add 2–3 key charts here: variance explained, factor loadings, cumulative factors.)*

## Limitations

- Sample starts in 2006 because of the 30-year bond gap.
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
