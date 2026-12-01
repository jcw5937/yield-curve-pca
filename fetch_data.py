"""
Download daily U.S. Treasury yields and context series from FRED.

No API key needed: FRED serves each series as a public CSV.
Run from the project folder:   python fetch_data.py
Output:                        data/yields.csv, data/context.csv
"""

import io
import sys
import time
from pathlib import Path

import pandas as pd
import requests

FRED_CSV = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}"

# Constant-maturity Treasury yields (percent, daily)
YIELD_SERIES = {
    "DGS3MO": "3M",
    "DGS6MO": "6M",
    "DGS1": "1Y",
    "DGS2": "2Y",
    "DGS3": "3Y",
    "DGS5": "5Y",
    "DGS7": "7Y",
    "DGS10": "10Y",
    "DGS30": "30Y",
}

# Context: effective fed funds rate (daily) and NBER recession indicator (daily, 1 = recession)
CONTEXT_SERIES = {
    "DFF": "fed_funds",
    "USRECD": "recession",
}

START_DATE = "2000-01-01"
DATA_DIR = Path(__file__).resolve().parent / "data"


def fetch_series(series_id: str) -> pd.Series:
    """Download one FRED series and return it as a float Series indexed by date."""
    url = FRED_CSV.format(series_id=series_id)
    response = requests.get(url, timeout=30)
    response.raise_for_status()

    # FRED marks missing days (holidays) with "."
    df = pd.read_csv(io.StringIO(response.text), na_values=".")
    date_col = df.columns[0]  # "observation_date" (older files used "DATE")
    df[date_col] = pd.to_datetime(df[date_col])

    series = df.set_index(date_col).iloc[:, 0].astype(float)
    series.index.name = "date"
    return series


def fetch_group(series_map: dict) -> pd.DataFrame:
    columns = {}
    for series_id, name in series_map.items():
        print(f"  downloading {series_id:7s} -> {name}")
        columns[name] = fetch_series(series_id)
        time.sleep(0.5)  # be polite to FRED
    df = pd.DataFrame(columns)
    return df.loc[START_DATE:]


def main() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    try:
        print("Treasury yields:")
        yields = fetch_group(YIELD_SERIES)
        print("Context series:")
        context = fetch_group(CONTEXT_SERIES)
    except requests.RequestException as err:
        sys.exit(
            f"Download failed: {err}\n"
            "Check your connection. If it persists, FRED may be rejecting the request: "
            "it drops connections from some User-Agent headers, so don't set a custom one."
        )

    yields.to_csv(DATA_DIR / "yields.csv")
    context.to_csv(DATA_DIR / "context.csv")
    print(f"\nSaved {len(yields):,} rows of yields ({yields.index.min():%Y-%m-%d} to {yields.index.max():%Y-%m-%d})")
    print(f"Files written to {DATA_DIR}")


if __name__ == "__main__":
    main()
