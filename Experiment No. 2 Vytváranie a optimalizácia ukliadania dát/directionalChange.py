import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Define the ticker symbol for S&P 500 index (Yahoo Finance uses '^GSPC')
ticker = "^GSPC"

# Define the start and end date based on the chart image
start_date = "1979-01-01"
end_date = "1998-02-27"

# Fetch the data from Yahoo Finance
spx_data = yf.download(ticker, start=start_date, end=end_date, interval="1mo")

# Save the data to a CSV file
spx_data.to_csv("SPX_1979_1998_monthly_data.csv")
print("Data saved to SPX_1979_1998_monthly_data.csv")

# Directional Change Chart Reduction Algorithm
def directional_change(close: np.array, high: np.array, low: np.array, sigma: float):
    up_zig = True  # Last extreme is a bottom. Next is a top. 
    tmp_max = high[0]
    tmp_min = low[0]
    tmp_max_i = 0
    tmp_min_i = 0
    tops = []
    bottoms = []

    for i in range(len(close)):
        if up_zig:  # Last extreme is a bottom
            if high[i] > tmp_max:
                tmp_max = high[i]
                tmp_max_i = i
            elif close[i] < tmp_max - tmp_max * sigma:
                top = [i, tmp_max_i, tmp_max]
                tops.append(top)
                up_zig = False
                tmp_min = low[i]
                tmp_min_i = i
        else:  # Last extreme is a top
            if low[i] < tmp_min:
                tmp_min = low[i]
                tmp_min_i = i
            elif close[i] > tmp_min + tmp_min * sigma:
                bottom = [i, tmp_min_i, tmp_min]
                bottoms.append(bottom)
                up_zig = True
                tmp_max = high[i]
                tmp_max_i = i

    return tops, bottoms

# Apply the directional change function with a sigma of 0.02
sigma = 0.02  # You can adjust this threshold
tops, bottoms = directional_change(spx_data['Close'].to_numpy(), spx_data['High'].to_numpy(), spx_data['Low'].to_numpy(), sigma)

# Combine tops and bottoms to get the reduced dataset
reduced_points = tops + bottoms
reduced_points.sort(key=lambda x: x[0])  # Sort by confirmation index

# Extract dates and prices for reduced data
reduced_dates = [spx_data.index[point[1]] for point in reduced_points]
reduced_prices = [point[2] for point in reduced_points]

# Print number of data points in the original and reduced datasets
print(f"Original data points: {len(spx_data)}")
print(f"Reduced data points: {len(reduced_points)}")

# Plotting original and reduced data side by side
fig, axs = plt.subplots(1, 2, figsize=(15, 6))

# Original data plot
axs[0].plot(spx_data.index, spx_data['Close'], label='Original Data', color='blue')
axs[0].set_title('S&P 500 Monthly Closing Prices (Original)')
axs[0].set_xlabel('Date')
axs[0].set_ylabel('Closing Price')
axs[0].grid(True)
axs[0].legend()

# Reduced data plot
axs[1].plot(spx_data.index, spx_data['Close'], label='Original Data', color='lightgray')
axs[1].plot(reduced_dates, reduced_prices, label='Reduced Data (Directional Change)', color='blue', marker='o')
axs[1].set_title('S&P 500 Monthly Closing Prices (Reduced)')
axs[1].set_xlabel('Date')
axs[1].set_ylabel('Closing Price')
axs[1].grid(True)
axs[1].legend()

# Show the plot
plt.tight_layout()
plt.show()
