"""
Download monthly U.S. Treasury yields and macro series from FRED for the recession model.

No API key needed: reuses fetch_series() from fetch_data.py.
Run from the project folder:   python fetch_monthly.py
Output:                        data/monthly.csv
"""

import sys
import time

import pandas as pd
import requests

from fetch_data import DATA_DIR, fetch_series

# Monthly Treasury yields (percent). TB3MS is a discount-basis T-bill rate; the notebook
# converts it to a bond-equivalent yield. GS7 starts in July 1969, which sets the sample start.
YIELD_SERIES = {
    "TB3MS": "3M",
    "GS1": "1Y",
    "GS3": "3Y",
    "GS5": "5Y",
    "GS7": "7Y",
    "GS10": "10Y",
}

# Context: NBER recession flag (1 = recession), fed funds, unemployment rate, CPI index
CONTEXT_SERIES = {
    "USREC": "recession",
    "FEDFUNDS": "fed_funds",
    "UNRATE": "unemployment",
    "CPIAUCSL": "cpi",
}

START_DATE = "1969-07-01"


def main() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    columns = {}
    try:
        for series_id, name in {**YIELD_SERIES, **CONTEXT_SERIES}.items():
            print(f"  downloading {series_id:8s} -> {name}")
            columns[name] = fetch_series(series_id)
            time.sleep(0.5)  # be polite to FRED
    except requests.RequestException as err:
        sys.exit(
            f"Download failed: {err}\n"
            "Check your connection. If it persists, FRED may be rejecting the request (see fetch_data.py)."
        )

    monthly = pd.DataFrame(columns).loc[START_DATE:]
    monthly.to_csv(DATA_DIR / "monthly.csv")
    print(f"\nSaved {len(monthly):,} months ({monthly.index.min():%Y-%m} to {monthly.index.max():%Y-%m})")
    print("Missing values per column:")
    print(monthly.isna().sum().to_string())
    print(f"File written to {DATA_DIR / 'monthly.csv'}")


if __name__ == "__main__":
    main()
