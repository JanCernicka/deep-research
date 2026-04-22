#!/usr/bin/env python3
"""
bearish_flags_agreement_all_tickers.py

For each ticker in the selected list, loops through orders 4–15,
detects bearish flag patterns on daily bars for 2023,
averages that day’s 30-min predictions, classifies into:
  • Agree    (avg_pred < THRESH_AGREE)
  • Disagree (avg_pred > THRESH_DISAGREE)
  • Neutral  (otherwise)
Prints a summary per ticker, then an overall summary across all tickers.
"""
import pandas as pd
import numpy as np
import yfinance as yf

from flags_pennants import find_flags_pennants_trendline

# Configuration
PARQUET_FILE    = "13_candle_predictions.parquet"
TICKERS         = ["MSI","MTB","MTCH","MTD","MU",
                   "NCLH","NDAQ","NDSN","NEE","NEM"]
START_DATE      = "2023-01-06"
END_DATE        = "2023-12-30"

# Thresholds
THRESH_AGREE    = -0.1   # predictor must be below this to "agree" with a bearish flag
THRESH_DISAGREE =  0.3   # predictor must be above this to "disagree" with a bearish flag

def analyze_ticker(ticker):
    # load and filter predictions
    preds = pd.read_parquet(PARQUET_FILE)
    preds = preds[preds.stock == ticker].copy()
    preds["date"] = pd.to_datetime(preds["date"])
    preds = preds.set_index("date").sort_index()
    preds = preds.loc[START_DATE:END_DATE]

    # download daily bars
    data = yf.download(
        ticker,
        start=START_DATE,
        end=END_DATE,
        auto_adjust=False
    )
    data.reset_index(inplace=True)
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = [c[0].lower() for c in data.columns]
    else:
        data.rename(columns=str.lower, inplace=True)
    data.set_index("date", inplace=True)
    data = data[['open','high','low','close','volume']]
    data[['open','high','low','close']] = np.log(data[['open','high','low','close']])

    closes = data['close'].to_numpy()

    # accumulators for this ticker
    total = agree = disagree = neutral = 0

    for order in range(4, 16):
        try:
            _, bear_flags, _, _ = find_flags_pennants_trendline(closes, order=order)
        except Exception:
            continue

        for flag in bear_flags:
            total += 1
            conf_date = data.index[flag.conf_x].date()
            day_preds = preds.loc[preds.index.date == conf_date, "prediction"]
            avg_pred  = day_preds.mean() if len(day_preds) else np.nan

            if avg_pred < THRESH_AGREE:
                agree += 1
            elif avg_pred > THRESH_DISAGREE:
                disagree += 1
            else:
                neutral += 1

    # compute percentages
    pct_a = agree/total*100 if total else 0.0
    pct_d = disagree/total*100 if total else 0.0
    pct_n = neutral/total*100 if total else 0.0

    print(f"\nTicker {ticker}:")
    print(f"  Total bearish-flag patterns: {total}")
    print(f"  Agree    (< {THRESH_AGREE}): {agree} ({pct_a:.1f}%)")
    print(f"  Disagree (> {THRESH_DISAGREE}): {disagree} ({pct_d:.1f}%)")
    print(f"  Neutral               : {neutral} ({pct_n:.1f}%)")

    return total, agree, disagree, neutral

def main():
    overall_total = overall_a = overall_d = overall_n = 0

    for tk in TICKERS:
        t, a, d, n = analyze_ticker(tk)
        overall_total += t
        overall_a     += a
        overall_d     += d
        overall_n     += n

    # overall summary
    pct_a = overall_a/overall_total*100 if overall_total else 0.0
    pct_d = overall_d/overall_total*100 if overall_total else 0.0
    pct_n = overall_n/overall_total*100 if overall_total else 0.0

    print("\n=== Overall across all tickers ===")
    print(f"Total bearish-flag patterns: {overall_total}")
    print(f"Agree    (< {THRESH_AGREE}): {overall_a} ({pct_a:.1f}%)")
    print(f"Disagree (> {THRESH_DISAGREE}): {overall_d} ({pct_d:.1f}%)")
    print(f"Neutral               : {overall_n} ({pct_n:.1f}%)")

if __name__ == "__main__":
    main()
