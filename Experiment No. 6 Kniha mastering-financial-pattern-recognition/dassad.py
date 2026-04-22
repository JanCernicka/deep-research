import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

# Download stock data for Boeing (BA) from Yahoo Finance
ticker = 'BA'
stock_data = yf.download(ticker, start='2006-10-01', end='2006-12-31')

# Save the data to a CSV file
stock_data.to_csv('boeing_stock_data.csv')

# Load the extracted data
data = pd.read_csv('boeing_stock_data.csv', index_col=0, parse_dates=True)

# Check for any invalid or missing values in the 'Close' column
data['Close'] = pd.to_numeric(data['Close'], errors='coerce')  # Coerce invalid values to NaN
data = data.dropna(subset=['Close'])  # Drop rows where 'Close' is NaN

# Plot the data
plt.figure(figsize=(10, 6))
plt.plot(data.index, data['Close'], linestyle='-', color='b', label='Closing Price')
plt.xlabel('Date')
plt.ylabel('Closing Price (USD)')
plt.title('Boeing Stock Price in 2006')
plt.legend()
plt.grid(True)
plt.show()
