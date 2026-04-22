#!/usr/bin/env python3
"""
count_ticker_day_avg_signs.py

For each (ticker, calendar-day) in your parquet files, compute the mean
of all 30-min predictions on that day, and report how many ticker-days
are strongly positive (>0.3), strongly negative (<-0.1), or neutral.
"""
import glob
import pandas as pd

# Thresholds
THRESH_HIGH =  0.3
THRESH_LOW  = -0.1

def main():
    # 1) load all date,stock,prediction
    files = glob.glob("*.parquet")
    if not files:
        print("No .parquet files found.")
        return

    dfs = []
    for fp in files:
        try:
            df = pd.read_parquet(fp, columns=['date','stock','prediction'])
        except Exception as e:
            print(f"  • Skipping {fp}: {e}")
            continue
        dfs.append(df)
    all_preds = pd.concat(dfs, ignore_index=True)

    # 2) convert timestamp to calendar date
    all_preds['date'] = pd.to_datetime(all_preds['date']).dt.date

    # 3) group by ticker & date, compute daily mean
    daily = (
        all_preds
        .groupby(['stock','date'], as_index=False)['prediction']
        .mean()
    )

    # 4) classify each ticker-day
    total = len(daily)
    strong_pos = (daily['prediction'] >  THRESH_HIGH).sum()
    strong_neg = (daily['prediction'] <  THRESH_LOW ).sum()
    neutral    = total - strong_pos - strong_neg

    # 5) report
    print(f"Total ticker-days:           {total}")
    print(f"Strongly positive (> {THRESH_HIGH}):   {strong_pos}  ({strong_pos/total:.1%})")
    print(f"Strongly negative (< {THRESH_LOW}):   {strong_neg}  ({strong_neg/total:.1%})")
    print(f"Neutral   (between) :         {neutral}  ({neutral/total:.1%})")

if __name__ == "__main__":
    main()
