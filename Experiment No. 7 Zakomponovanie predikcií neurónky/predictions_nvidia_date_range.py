#!/usr/bin/env python3
import glob
import pandas as pd
import argparse

def find_date_range(parquet_dir: str, pattern: str, ticker: str):
    """
    Scans parquet_dir for files matching pattern, filters for `ticker`,
    and prints the overall min/max of the 'date' column.
    """
    files = glob.glob(f"{parquet_dir}/{pattern}")
    if not files:
        print(f"No parquet files found in {parquet_dir}/{pattern}")
        return
    
    all_dates = []
    for fp in files:
        try:
            # only load the two needed columns for speed
            df = pd.read_parquet(fp, columns=['stock', 'date'])
        except Exception as e:
            print(f"  • Skipping {fp}: {e}")
            continue
        
        df_t = df[df['stock'] == ticker]
        if df_t.empty:
            continue
        
        # ensure datetime
        dates = pd.to_datetime(df_t['date'], errors='coerce').dropna()
        all_dates.append(dates)
        print(f"  • {fp}: {dates.min().date()} → {dates.max().date()}")
    
    if not all_dates:
        print(f"No records for ticker '{ticker}' found in any files.")
        return
    
    combined = pd.concat(all_dates)
    print("\nOverall date range for", ticker, "is:")
    print(" ", combined.min().date(), "→", combined.max().date())

if __name__ == "__main__":
    p = argparse.ArgumentParser(
        description="Find the date range of a given ticker in a set of Parquet files"
    )
    p.add_argument(
        "-d", "--dir",
        default=".",
        help="Directory containing your parquet files (default: current)"
    )
    p.add_argument(
        "-p", "--pattern",
        default="*_candle_predictions.parquet",
        help="Filename glob to match your parquet files"
    )
    p.add_argument(
        "-t", "--ticker",
        default="NVDA",
        help="Ticker symbol to search for (default: NVDA)"
    )
    args = p.parse_args()
    
    find_date_range(args.dir, args.pattern, args.ticker)

