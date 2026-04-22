#!/usr/bin/env python3
"""
count_prediction_signs.py

Scans all parquet files in the current directory for a 'prediction' column,
and reports the count and percentage of positive, negative, and zero values
both per-file and overall.
"""
import glob
import pandas as pd

def analyze_file(fp):
    """
    Read the parquet file at fp, count positive, negative, and zero predictions.
    Returns a dict with counts and total.
    """
    df = pd.read_parquet(fp, columns=['prediction'])
    # Drop NaNs
    preds = df['prediction'].dropna()
    total = len(preds)
    pos = (preds > 0).sum()
    neg = (preds < 0).sum()
    zero = (preds == 0).sum()
    return {
        'file': fp,
        'total': total,
        'positive': pos,
        'negative': neg,
        'zero': zero,
        'pct_positive': pos / total if total else 0.0,
        'pct_negative': neg / total if total else 0.0,
        'pct_zero': zero / total if total else 0.0
    }

def main():
    files = glob.glob("*.parquet")
    if not files:
        print("No parquet files found in current directory.")
        return

    results = []
    for fp in files:
        try:
            stats = analyze_file(fp)
        except Exception as e:
            print(f"Failed to process {fp}: {e}")
            continue
        results.append(stats)
        print(f"\nFile: {fp}")
        print(f"  Total predictions : {stats['total']}")
        print(f"  Positive          : {stats['positive']}  ({stats['pct_positive']:.1%})")
        print(f"  Negative          : {stats['negative']}  ({stats['pct_negative']:.1%})")
        print(f"  Zero              : {stats['zero']}  ({stats['pct_zero']:.1%})")

    # Overall totals
    overall = {
        'total': sum(r['total'] for r in results),
        'positive': sum(r['positive'] for r in results),
        'negative': sum(r['negative'] for r in results),
        'zero': sum(r['zero'] for r in results)
    }
    print("\n=== Overall across all files ===")
    tot = overall['total']
    pos = overall['positive']
    neg = overall['negative']
    zero = overall['zero']
    print(f"Total predictions : {tot}")
    print(f"Positive          : {pos}  ({pos/tot:.1%})")
    print(f"Negative          : {neg}  ({neg/tot:.1%})")
    print(f"Zero              : {zero}  ({zero/tot:.1%})")

if __name__ == "__main__":
    main()
