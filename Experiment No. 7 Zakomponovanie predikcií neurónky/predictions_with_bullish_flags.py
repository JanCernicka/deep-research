#!/usr/bin/env python3
"""
nvda_thresholded_agreement.py

Loops through orders 4–15, detects NVDA bullish flag patterns on daily bars for 2023,
for each pattern confirmation date averages the 30-min predictions
from your parquet file over that calendar day, classifies each into:
  • Agree   (avg_pred >  0.3)
  • Disagree(avg_pred < -0.1)
  • Neutral (otherwise)
Prints counts and percentages per order, and then an overall summary.
"""
import pandas as pd
import numpy as np
import yfinance as yf

from flags_pennants import find_flags_pennants_trendline

# Configuration
PARQUET_FILE = "13_candle_predictions.parquet"
TICKER       = "NVDA"
START_DATE   = "2023-01-06"
END_DATE     = "2023-12-30"

# Thresholds
THRESH_AGREE    =  0.3
THRESH_DISAGREE = -0.1

def main():
    # 1) Load 30-min predictions and isolate NVDA
    preds = pd.read_parquet(PARQUET_FILE)
    preds = preds[preds.stock == TICKER].copy()
    preds["date"] = pd.to_datetime(preds["date"])
    preds = preds.set_index("date").sort_index()
    preds = preds.loc[START_DATE:END_DATE]

    # 2) Download NVDA daily OHLC for 2023
    data_daily = yf.download(
        TICKER,
        start=START_DATE,
        end=END_DATE,
        auto_adjust=False
    )
    data_daily.reset_index(inplace=True)
    if isinstance(data_daily.columns, pd.MultiIndex):
        data_daily.columns = [col[0].lower() for col in data_daily.columns]
    else:
        data_daily.rename(columns=lambda x: x.lower(), inplace=True)
    data_daily.set_index('date', inplace=True)
    data_daily = data_daily[['open','high','low','close','volume']]
    data_daily[['open','high','low','close']] = np.log(data_daily[['open','high','low','close']])

    # 3) Loop orders 4–15 and classify each flag
    print("Order | Total | Agree | Disagree | Neutral | %Agree | %Disagree | %Neutral")
    print("----------------------------------------------------------------------")

    overall_total = overall_a = overall_d = overall_n = 0
    closes = data_daily["close"].to_numpy()

    for order in range(4, 16):
        try:
            bull_flags, _, _, _ = find_flags_pennants_trendline(closes, order=order)
        except Exception:
            # if detection fails, skip this order
            continue

        total = len(bull_flags)
        cnt_a = cnt_d = cnt_n = 0

        for flag in bull_flags:
            conf_date = data_daily.index[flag.conf_x].date()
            day_preds = preds.loc[preds.index.date == conf_date, "prediction"]
            avg_pred  = day_preds.mean() if len(day_preds) else np.nan

            if avg_pred > THRESH_AGREE:
                cnt_a += 1
            elif avg_pred < THRESH_DISAGREE:
                cnt_d += 1
            else:
                cnt_n += 1

        # accumulate overall
        overall_total += total
        overall_a += cnt_a
        overall_d += cnt_d
        overall_n += cnt_n

        # compute percentages
        if total == 0:
            p_a = p_d = p_n = np.nan
        else:
            p_a = cnt_a/total * 100
            p_d = cnt_d/total * 100
            p_n = cnt_n/total * 100

        print(f"{order:5d} | {total:5d} | {cnt_a:5d} | {cnt_d:8d} | {cnt_n:7d} | "
              f"{p_a:6.1f}% | {p_d:9.1f}% | {p_n:8.1f}%")

    # 4) Overall summary
    print("\nOverall across orders 4–15:")
    print(f"  Total patterns : {overall_total}")
    print(f"  Agree           : {overall_a} ({overall_a/overall_total:.1%})")
    print(f"  Disagree        : {overall_d} ({overall_d/overall_total:.1%})")
    print(f"  Neutral         : {overall_n} ({overall_n/overall_total:.1%})")

if __name__ == "__main__":
    main()
