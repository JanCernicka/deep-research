import yfinance as yf
import talib
import pandas as pd
import mplfinance as mpf

# Define the stock ticker and date range
ticker = 'AAPL'
start_date = "2023-01-01"
end_date = "2023-12-31"

# Download historical data from Yahoo Finance
data = yf.download(ticker, start=start_date, end=end_date)

if data.empty:
    print("No data downloaded. Check the ticker or date range.")
else:
    print("Downloaded data:")
    print(data.head())

    # If columns are a MultiIndex (common with yfinance), flatten them.
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)
        print("Flattened columns:", data.columns)

    # Detect the Engulfing pattern using TA‑Lib.
    # The CDLENGULFING function returns positive values for bullish engulfing,
    # negative for bearish engulfing, and 0 when no pattern is detected.
    data['Engulfing'] = talib.CDLENGULFING(
        data['Open'].values,
        data['High'].values,
        data['Low'].values,
        data['Close'].values
    )

    # Filter for dates with a detected Engulfing pattern (non-zero values)
    engulfing_signals = data[data['Engulfing'] != 0]
    if engulfing_signals.empty:
        print("No Engulfing patterns detected in the specified period.")
    else:
        print("Engulfing patterns detected on the following dates:")
        print(engulfing_signals[['Engulfing']])

        # Plot a window of data around each detected pattern (20-day window)
        window = 10  # days before and after the pattern date
        for pattern_date in engulfing_signals.index:
            loc = data.index.get_loc(pattern_date)
            start_loc = max(0, loc - window)
            end_loc = min(len(data), loc + window + 1)
            subset = data.iloc[start_loc:end_loc].copy()
            subset = subset[['Open', 'High', 'Low', 'Close', 'Volume']]
            
            title = f"Engulfing Pattern on {pattern_date.date()} (Value: {data.loc[pattern_date, 'Engulfing']})"
            mpf.plot(
                subset,
                type='candle',
                style='charles',
                title=title,
                figsize=(10, 6)
            )
