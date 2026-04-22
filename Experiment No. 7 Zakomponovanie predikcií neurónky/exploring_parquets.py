#!/usr/bin/env python3
"""
explore_parquet.py

Loads all *_candle_predictions.parquet files in the current folder,
and for each ticker computes:
  - record_count: total 30-min prediction rows
  - start: earliest timestamp
  - end:   latest timestamp
  - days:  number of unique calendar dates
Prints a sorted summary by record_count descending.
"""
import glob
import pandas as pd

def main():
    # 1) Find all candle-prediction files
    files = glob.glob("*_candle_predictions.parquet")
    if not files:
        print("No parquet files matching '*_candle_predictions.parquet' found.")
        return

    # 2) Read them all
    dfs = []
    for fp in files:
        try:
            df = pd.read_parquet(fp, columns=['date', 'stock'])
        except Exception as e:
            print(f"  • Skipping {fp}: {e}")
            continue
        dfs.append(df)
    all_df = pd.concat(dfs, ignore_index=True)

    # 3) Convert to datetime
    all_df['date'] = pd.to_datetime(all_df['date'])

    # 4) Group by stock
    stats = (
        all_df
        .groupby('stock')
        .agg(
            record_count=('date','size'),
            start=('date','min'),
            end=('date','max'),
            unique_days=('date', lambda s: s.dt.date.nunique())
        )
        .sort_values('record_count', ascending=False)
    )

    # 5) Print summary
    pd.set_option('display.max_rows', None)
    print(stats)

if __name__ == "__main__":
    main()
