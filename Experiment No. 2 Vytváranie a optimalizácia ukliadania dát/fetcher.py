import yfinance as yf
import pandas as pd
import os

def fetch_and_export_stock_data(ticker, start_date, end_date, metrics=None, directory="stock_data", explanation=""):
    """
    Fetches historical stock data for a given ticker symbol between specified dates, exports it to a CSV file,
    and saves a text file with an explanation.

    Parameters:
    - ticker (str): Ticker symbol of the stock or index (e.g., '^DJI' for Dow Jones).
    - start_date (str): Start date in 'YYYY-MM-DD' format.
    - end_date (str): End date in 'YYYY-MM-DD' format.
    - metrics (list): List of metrics to retrieve (e.g., ['Open', 'Close']). If None, fetches all.
    - directory (str): Directory where the CSV and text files will be saved (default is "stock_data").
    - explanation (str): Explanation text to save in a separate .txt file.

    Returns:
    - pandas.DataFrame: DataFrame containing the requested stock data.
    """
    # Create the directory if it doesn't exist
    if not os.path.exists(directory):
        os.makedirs(directory)

    # Fetch data from Yahoo Finance
    stock_data = yf.download(ticker, start=start_date, end=end_date)
    
    # Filter columns if specific metrics are requested
    if metrics:
        stock_data = stock_data[metrics]

    # Define file paths
    csv_file_path = os.path.join(directory, f"{ticker}_data.csv")
    txt_file_path = os.path.join(directory, f"{ticker}_explanation.txt")

    # Export the data to a CSV file
    stock_data.to_csv(csv_file_path)

    # Write the explanation to a text file
    with open(txt_file_path, "w") as file:
        file.write(explanation)

    print(f"Data exported to {csv_file_path}")
    print(f"Explanation saved to {txt_file_path}")

    return stock_data
# trend spider automated chart, vymysliet alternivy
# Example usage
ticker = "^DJI"  # Ticker symbol for Dow Jones Industrial Average
start_date = "2006-04-30"
end_date = "2010-01-01"
metrics = ["Open", "Close", "High", "Low"]  # Optional; retrieve all metrics if not specified
directory = "dow_jones_data"  # Directory to save the files
explanation = """
Below is the monthly chart of the Dow Jones Industrial Average 30 from 2000 to 2012 which shows
the downtrend example. This Average recorded the highest of US$13,930 on October, 2007 and
then came the 2008 financial crisis triggered by the bankruptcy of Lehman Brothers, and fell down
to US$7,062 on February, 2009.
Line 1 drawn from A to B and extended.
Line 2 drawn from B to C and extended was added because the pitch of falling became much faster.
The turning point of the stock price was the price just over the Line 2 and after that the price was
rising up tremendously. Especially, the time when the price crossed over Line 1, the market became
more confident on the uptrend.
There are several methods of trend line analysis like level line analysis, channel line analysis
focusing on the detailed movement, fan line analysis focusing on the long-term wave of movement
and levelling-off trend analysis.
"""  # The explanation text

# Fetch data, export it to files, and save the explanation
stock_data = fetch_and_export_stock_data(ticker, start_date, end_date, metrics, directory, explanation)
