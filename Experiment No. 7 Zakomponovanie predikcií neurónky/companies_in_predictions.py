#!/usr/bin/env python3
import glob
import pandas as pd

def list_companies(parquet_dir: str = ".", pattern: str = "*.parquet"):
    """
    Scans parquet_dir for parquet files matching pattern,
    reads each into a DataFrame, and collects unique 'stock' values.
    """
    files = glob.glob(f"{parquet_dir}/{pattern}")
    if not files:
        print(f"No parquet files found in {parquet_dir}/{pattern}")
        return
    
    unique_stocks = set()
    for fp in files:
        try:
            df = pd.read_parquet(fp)
        except Exception as e:
            print(f"Failed to read {fp}: {e}")
            continue
        
        if 'stock' not in df.columns:
            print(f"→ `{fp}` has no `stock` column; skipping.")
            continue
        
        stocks = df['stock'].dropna().unique()
        unique_stocks.update(stocks)
        print(f"Read {len(stocks)} tickers from {fp}")
    
    print("\n=== All unique tickers found ===")
    for ticker in sorted(unique_stocks):
        print(ticker)

if __name__ == "__main__":
    # Change '.' to the directory containing your parquet files if needed
    list_companies(parquet_dir=".", pattern="*_candle_predictions.parquet")
