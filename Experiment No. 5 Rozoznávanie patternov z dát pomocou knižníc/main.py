import yfinance as yf
import pandas as pd
from custom_flag_detector import detect_flag_patterns, plot_flag_pattern

# Set the ticker and date range.
ticker = 'AAPL'  # You can change this to a more volatile ticker if desired.
start_date = '2022-01-01'
end_date = '2022-12-31'

# Download historical data using yfinance.
data = yf.download(ticker, start=start_date, end=end_date)

# Ensure the data has the required columns and a proper datetime index.
data = data[['Open', 'High', 'Low', 'Close', 'Volume']]
data.index = pd.to_datetime(data.index)

# Detect bullish flag patterns with chosen parameters.
patterns = detect_flag_patterns(
    data,
    flagpole_length=3,           # Number of days in the flagpole.
    flag_length=5,               # Number of days in the flag (consolidation period).
    flagpole_return_threshold=0.05,  # At least a 5% move in the flagpole.
    consolidation_factor=0.5     # Consolidation range must be less than 50% of the flagpole move.
)

if not patterns:
    print("No bullish flag patterns detected.")
else:
    print(f"Detected {len(patterns)} bullish flag pattern(s).")
    for pattern in patterns:
        print(pattern)
        # Plot the detected pattern with extra days for context.
        plot_flag_pattern(data, pattern, extra_days=2)
