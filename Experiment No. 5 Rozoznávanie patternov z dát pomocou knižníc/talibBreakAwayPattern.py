import yfinance as yf
import talib
import pandas as pd
import mplfinance as mpf

# Define the stock ticker and a longer date range
ticker = 'NVDA'
start_date = "2015-01-01"
end_date = "2023-12-31"

# Download historical data from Yahoo Finance
data = yf.download(ticker, start=start_date, end=end_date)
data = data[['Open', 'High', 'Low', 'Close', 'Volume']]
data.sort_index(inplace=True)

# Flatten the columns if necessary (if MultiIndex exists)
if isinstance(data.columns, pd.MultiIndex):
    data.columns = data.columns.get_level_values(0)

# Detect the Breakaway pattern using TA‑Lib
# Use .ravel() to ensure inputs are 1D arrays
data['Breakaway'] = talib.CDLBREAKAWAY(
    data['Open'].values.ravel(),
    data['High'].values.ravel(),
    data['Low'].values.ravel(),
    data['Close'].values.ravel()
)

# Filter for dates with a detected Breakaway pattern
breakaway_signals = data[data['Breakaway'] != 0]
if breakaway_signals.empty:
    print("No Breakaway patterns detected in the specified period for", ticker)
else:
    print("Breakaway patterns detected on the following dates for", ticker)
    print(breakaway_signals[['Breakaway']])
    
    # Set a larger window (30 days total: 15 days before and after the pattern date)
    window = 15  
    for pattern_date in breakaway_signals.index:
        loc = data.index.get_loc(pattern_date)
        start_loc = max(0, loc - window)
        end_loc = min(len(data), loc + window + 1)
        subset = data.iloc[start_loc:end_loc].copy()
        subset = subset[['Open', 'High', 'Low', 'Close', 'Volume']]
        
        title = (f"Breakaway Pattern on {pattern_date.date()} "
                 f"(Value: {data.loc[pattern_date, 'Breakaway']})")
        mpf.plot(
            subset,
            type='candle',
            style='charles',
            title=title,
            figsize=(10, 6)
        )
