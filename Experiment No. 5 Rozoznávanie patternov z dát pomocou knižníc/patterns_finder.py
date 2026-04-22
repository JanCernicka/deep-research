import talib
import mplfinance as mpf
import pandas as pd

def detect_and_plot_patterns(data, window=10):
    """
    Detects five commonly appearing candlestick patterns in the given DataFrame
    and plots each occurrence in a separate candlestick chart.

    The DataFrame must have columns: ['Open', 'High', 'Low', 'Close', 'Volume'].

    :param data: pd.DataFrame with price data (Open, High, Low, Close, Volume).
    :param window: Number of days before and after the pattern date to include in the plot.
    """
    # Define five common patterns (name -> TA-Lib function)
    patterns = {
        'Hammer': talib.CDLHAMMER,           # Single-candle bullish reversal
        'Doji': talib.CDLDOJI,               # Single-candle indecision
        'Engulfing': talib.CDLENGULFING,     # Two-candle reversal
        'Harami': talib.CDLHARAMI,           # Two-candle potential reversal
        'ShootingStar': talib.CDLSHOOTINGSTAR # Single-candle bearish reversal
    }

    # Convert columns to 1D arrays for TA-Lib
    opens = data['Open'].values.ravel()
    highs = data['High'].values.ravel()
    lows = data['Low'].values.ravel()
    closes = data['Close'].values.ravel()

    for pattern_name, pattern_func in patterns.items():
        # Apply the TA-Lib function
        data[pattern_name] = pattern_func(opens, highs, lows, closes)

        # Identify all dates where the pattern was detected (non-zero values)
        signals = data[data[pattern_name] != 0]

        if signals.empty:
            print(f"No {pattern_name} patterns detected.")
        else:
            for signal_date in signals.index:
                loc = data.index.get_loc(signal_date)
                start_loc = max(0, loc - window)
                end_loc = min(len(data), loc + window + 1)

                # Extract the window of data around the pattern date
                subset = data.iloc[start_loc:end_loc].copy()
                subset = subset[['Open', 'High', 'Low', 'Close', 'Volume']]

                # Build a chart title with the pattern name and the signal's numeric value
                # (e.g., positive for bullish, negative for bearish in some patterns)
                title = (
                    f"{pattern_name} on {signal_date.date()} "
                    f"(Value: {data.loc[signal_date, pattern_name]})"
                )

                # Plot the candlestick chart using mplfinance
                mpf.plot(
                    subset,
                    type='candle',
                    style='charles',
                    title=title,
                    figsize=(10, 6)
                )
