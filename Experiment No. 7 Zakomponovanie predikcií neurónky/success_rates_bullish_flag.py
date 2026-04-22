#!/usr/bin/env python3
"""
auto_batch_evaluate_bullish_patterns_all.py

1) Scans all *_candle_predictions.parquet files and finds every ticker
   along with its min/max timestamps.
2) For each ticker, loops orders 4–15, detects bullish flags on daily bars
   over that ticker’s full available span, evaluates correctness, classifies
   by neural-net agreement, and collects results.
3) Saves all patterns to CSV and prints an overall success-by-agreement summary.
"""
import glob
import pandas as pd
import numpy as np
import yfinance as yf

from flags_pennants import find_flags_pennants_trendline

# Order range
ORDER_MIN, ORDER_MAX = 4, 15

# NN-agreement thresholds
THRESH_AGREE    =  0.3
THRESH_DISAGREE = -0.1

# File globs
PARQUET_GLOB = "*_candle_predictions.parquet"

def discover_all_tickers():
    """Read all prediction files and return a DataFrame of every ticker's record_count, min/max date."""
    files = glob.glob(PARQUET_GLOB)
    dfs = []
    for fp in files:
        try:
            df = pd.read_parquet(fp, columns=['date','stock'])
        except:
            continue
        dfs.append(df)
    all_df = pd.concat(dfs, ignore_index=True)
    all_df['date'] = pd.to_datetime(all_df['date'])
    stats = (
        all_df
        .groupby('stock')
        .agg(
            record_count=('date','size'),
            start_dt=('date','min'),
            end_dt=('date','max')
        )
        .sort_values('record_count', ascending=False)
    )
    return stats

def load_predictions(ticker, start, end):
    """Load and concatenate all parquet files, filter to this ticker and date range."""
    files = glob.glob(PARQUET_GLOB)
    parts = []
    for fp in files:
        df = pd.read_parquet(fp, columns=['date','stock','prediction'])
        parts.append(df)
    preds = pd.concat(parts, ignore_index=True)
    preds['date'] = pd.to_datetime(preds['date'])
    preds = preds[(preds.stock==ticker) & (preds.date>=start) & (preds.date<=end)]
    preds = preds.set_index('date').sort_index()
    return preds

def evaluate_ticker(ticker, start_dt, end_dt):
    """Evaluate bullish flags for one ticker between start_dt and end_dt."""
    # load preds
    preds = load_predictions(ticker, start_dt, end_dt)

    # download daily bars
    data = yf.download(ticker, start=start_dt, end=end_dt, auto_adjust=False)
    data.reset_index(inplace=True)
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = [c[0].lower() for c in data.columns]
    else:
        data.rename(columns=lambda x: x.lower(), inplace=True)
    data.set_index('date', inplace=True)
    data = data[['open','high','low','close','volume']]
    data[['open','high','low','close']] = np.log(data[['open','high','low','close']])
    if data.index.tz:
        data.index = data.index.tz_localize(None)

    closes = data['close'].to_numpy()
    out = []

    for order in range(ORDER_MIN, ORDER_MAX+1):
        try:
            bull_flags, _, _, _ = find_flags_pennants_trendline(closes, order=order)
        except:
            continue

        for flag in bull_flags:
            ci = flag.conf_x
            conf_price = closes[ci]
            pole_h      = flag.pole_height
            thresh_p    = conf_price + 0.1*pole_h
            length      = flag.flag_width
            future      = closes[ci+1:ci+1+length]

            # success
            success = False
            for p in future:
                if p < conf_price:
                    success=False; break
                if p > thresh_p:
                    success=True; break

            # NN agreement
            d = data.index[ci].date()
            day_preds = preds.loc[preds.index.date==d, "prediction"]
            avg_pred  = day_preds.mean() if not day_preds.empty else np.nan
            if avg_pred > THRESH_AGREE:
                state = "agree"
            elif avg_pred < THRESH_DISAGREE:
                state = "disagree"
            else:
                state = "neutral"

            out.append({
                "ticker":       ticker,
                "order":        order,
                "conf_date":    d,
                "conf_price":   conf_price,
                "thresh_price": thresh_p,
                "pole_h":       pole_h,
                "flag_len":     length,
                "avg_pred":     avg_pred,
                "agree_state":  state,
                "success":      success
            })

    return pd.DataFrame(out)

def main():
    stats = discover_all_tickers()
    print("Found tickers:\n", stats, "\n")

    all_results = []
    for ticker, row in stats.iterrows():
        sd = row['start_dt'].date().isoformat()
        ed = row['end_dt'].date().isoformat()
        print(f"→ Processing {ticker}: {row['record_count']} bars from {sd} to {ed}")
        df = evaluate_ticker(ticker, sd, ed)
        all_results.append(df)

    results = pd.concat(all_results, ignore_index=True)
    results.to_csv("bullish_flag_evaluation_all.csv", index=False)
    print("\nWrote results to bullish_flag_evaluation_all.csv")

    summary = (
        results
        .groupby("agree_state")["success"]
        .agg(total="size", successes="sum")
    )
    summary["success_rate"] = summary["successes"]/summary["total"]
    print("\nOverall success by agreement state:\n", summary.to_string(float_format="%.1f"))

if __name__ == "__main__":
    main()
