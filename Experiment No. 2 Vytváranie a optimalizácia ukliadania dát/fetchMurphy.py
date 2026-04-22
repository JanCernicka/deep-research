import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

# Define the ticker symbol for S&P 500 index (Yahoo Finance uses '^GSPC' for S&P 500)
ticker = "^GSPC"

# Define the start and end date based on the chart image
start_date = "1979-01-01"
end_date = "1998-02-27"

# Fetch the data from Yahoo Finance
spx_data = yf.download(ticker, start=start_date, end=end_date, interval="1mo")

# Save the data to a CSV file
spx_data.to_csv("SPX_1979_1998_monthly_data.csv")
print("Data saved to SPX_1979_1998_monthly_data.csv")

# Plotting the data to resemble the monthly line chart
plt.figure(figsize=(12, 6))
plt.plot(spx_data.index, spx_data['Close'], label='S&P 500 Monthly Close', color='blue')

# Add title and labels
plt.title('S&P 500 Monthly Closing Prices (1979 - 1998)')
plt.xlabel('Date')
plt.ylabel('Closing Price')
plt.grid(True)
plt.legend()

# Show and save the plot
plt.savefig("SPX_1979_1998_monthly_chart.png")
plt.show()
