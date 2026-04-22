import pandas as pd

# Load one of your Parquet files
df = pd.read_parquet("11_candle_predictions.parquet")

# Make sure 'date' is a proper datetime
df['date'] = pd.to_datetime(df['date'])

# Compute differences between successive timestamps
deltas = df['date'].sort_values().diff().dropna()

# What’s the most frequent interval?
most_common = deltas.mode()[0]
print("Most common interval:", most_common)
