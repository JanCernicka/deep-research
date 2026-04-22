import os
import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from openai import OpenAI
import json

# Import our harmonic pattern detection functions and definitions
from directional_change import get_extremes  # Assumes you have this module
from harmonic_patterns import (
    find_xabcd,
    plot_pattern,
    ALL_PATTERNS,
    XABCDFound
)
from math import log

# Initialize OpenAI API Client
client = OpenAI()

# Function to fetch stock info (name, sector)
def get_stock_info(ticker):
    """Fetch stock company name and sector from Yahoo Finance"""
    stock = yf.Ticker(ticker)
    info = stock.info
    return {
        "ticker": ticker,
        "company_name": info.get("longName", ticker),
        "sector": info.get("sector", "Unknown")
    }

# Function to generate AI explanation for a Gartley pattern using OpenAI API
def explain_gartley_pattern(pattern_summary):
    """Generate an AI-driven explanation of a detected Gartley pattern"""
    stock_info = get_stock_info(pattern_summary["ticker"])

    messages = [
        {
            "role": "system",
            "content": [
                {
                    "type": "text",
                    "text": (
                        "You are an AI technical analysis educator. A Gartley pattern has been detected in a financial dataset. "
                        "Your job is to explain this pattern in the context of the provided market data.\n\n"
                        "The stock under analysis is {ticker} ({company_name}), which operates in the {sector} sector.\n\n"
                        "Explain the significance of the detected Gartley pattern (Gartley) and its implications. Describe how traders interpret this pattern with respect to key price movements, support/resistance levels, and volume trends. "
                        "Use an informative and educational tone in Slovak language. When you reference the pattern, provide the Slovak name followed by the English in parentheses."
                    ).format(
                        ticker=stock_info["ticker"],
                        company_name=stock_info["company_name"],
                        sector=stock_info["sector"]
                    )
                }
            ]
        },
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "Here are the details of the detected Gartley pattern:"},
                {"type": "text", "text": json.dumps(pattern_summary, indent=4)}
            ]
        }
    ]

    try:
        completion = client.chat.completions.create(
            model="gpt-4o-mini",  # Adjust to your model as needed
            messages=messages,
        )
    except Exception as e:
        print(f"Error calling OpenAI API: {e}")
        return "Failed to generate AI explanation."

    return completion.choices[0].message.content

# -------------------- Main Script --------------------

# Set ticker and date range
ticker = 'DIS'
start_date = '2018-08-21'
end_date = '2021-03-13'

# Download historical data from Yahoo Finance
yf_data = yf.download(ticker, start=start_date, end=end_date, auto_adjust=False)

# Reset index to make 'Date' a column
yf_data.reset_index(inplace=True)

# Flatten Multi-Index Columns (if needed)
if isinstance(yf_data.columns, pd.MultiIndex):
    yf_data.columns = [col[0].lower() for col in yf_data.columns]  # Extract first level and lowercase names
else:
    yf_data.rename(columns=lambda x: x.lower(), inplace=True)  # Ensure lowercase for consistency

# Set the index to datetime
yf_data.set_index('date', inplace=True)

# Ensure required columns exist for mplfinance
yf_data = yf_data[['open', 'high', 'low', 'close', 'volume']]

# Apply log transformation if BTC dataset was log-transformed
yf_data[['open', 'high', 'low', 'close']] = np.log(yf_data[['open', 'high', 'low', 'close']])

# Convert close prices to NumPy array
close_prices = yf_data['close'].to_numpy()


# --- Harmonic Pattern Detection Steps ---

# Set a sigma threshold for directional changes (adjust as needed)
sigma = 0.01
extremes = get_extremes(yf_data, sigma)

# Use an error threshold (for matching the pattern ratios)
err_thresh = 0.2

# Run pattern detection to find XABCD patterns
output = find_xabcd(yf_data, extremes, err_thresh)

# Filter for bullish Gartley patterns
gartley_data = output.get("Gartley")

if gartley_data is None or len(gartley_data["bull_patterns"]) == 0:
    print("No bullish Gartley pattern detected.")
else:
    # Use the first detected bullish Gartley pattern
    pattern = gartley_data["bull_patterns"][0]
    print("Bullish Gartley pattern detected. Plotting the pattern...")
    # Plot the pattern on a candlestick chart
    plot_pattern(yf_data, pattern, pad=3)

    # Prepare a summary for the AI explanation
    pattern_summary = {
        "ticker": ticker,
        "pattern_type": "Gartley",
        "X": pattern.X,
        "A": pattern.A,
        "B": pattern.B,
        "C": pattern.C,
        "D": pattern.D,
        "error": pattern.error,
        "bull": pattern.bull
    }

    print("\nGenerating AI explanation for the Gartley pattern...\n")
    explanation = explain_gartley_pattern(pattern_summary)
    print(explanation)
