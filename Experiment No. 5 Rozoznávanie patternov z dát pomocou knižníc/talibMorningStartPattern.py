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

    # Flatten multi-index columns if necessary.
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)
        print("Flattened columns:", data.columns)

    # Detect the Morning Star pattern using TA‑Lib.
    # The function returns non-zero values when the pattern is detected.
    data['MorningStar'] = talib.CDLMORNINGSTAR(
        data['Open'].values,
        data['High'].values,
        data['Low'].values,
        data['Close'].values
    )

    # Filter for dates where the Morning Star pattern was detected.
    morning_star_signals = data[data['MorningStar'] != 0]
    if morning_star_signals.empty:
        print("No Morning Star patterns detected in the specified period.")
    else:
        print("Morning Star patterns detected on the following dates:")
        print(morning_star_signals[['MorningStar']])

        # Plot a 20-day window (10 days before and after) around each detected pattern.
        window = 10  # days before and after the pattern date
        for pattern_date in morning_star_signals.index:
            loc = data.index.get_loc(pattern_date)
            start_loc = max(0, loc - window)
            end_loc = min(len(data), loc + window + 1)
            subset = data.iloc[start_loc:end_loc].copy()
            subset = subset[['Open', 'High', 'Low', 'Close', 'Volume']]
            
            title = f"Morning Star Pattern on {pattern_date.date()} (Value: {data.loc[pattern_date, 'MorningStar']})"
            mpf.plot(
                subset,
                type='candle',
                style='charles',
                title=title,
                figsize=(10, 6)
            )
