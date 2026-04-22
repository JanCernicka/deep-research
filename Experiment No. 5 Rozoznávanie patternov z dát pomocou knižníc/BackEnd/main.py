import os
import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from openai import OpenAI
import json

# Import flag detection functions
from flags_pennants import find_flags_pennants_trendline, plot_flag

# OpenAI API Client
client = OpenAI()

# Set ticker and date range
ticker = 'NVDA'
start_date='2023-01-06'
end_date = '2023-12-30'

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

# Define order for local extremes detection
order = 4

# Run flag/pennant detection
bull_flags, bear_flags, bull_pennants, bear_pennants = find_flags_pennants_trendline(close_prices, order)

# Print counts of detected patterns
print("Bullish Flags found:", len(bull_flags))
print("Bearish Flags found:", len(bear_flags))
print("Bullish Pennants found:", len(bull_pennants))
print("Bearish Pennants found:", len(bear_pennants))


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


# Function to generate AI explanation using OpenAI API
def explain_flag_pattern(pattern_summary):
    """Generate an AI-driven explanation of a detected flag pattern"""
    stock_info = get_stock_info(pattern_summary["ticker"])

    # Build messages
    messages = [
        {
            "role": "system",
            "content": [
                {
                    "type": "text",
                    "text": (
                        "You are an AI technical analysis educator. A flag pattern has been detected in a financial dataset. "
                        "Your job is to explain this pattern in the context of the provided market data.\n\n"
                        "The stock under analysis is {ticker} ({company_name}), which operates in the {sector} sector.\n\n"
                        "Explain the significance of the detected flag pattern, its implications, and how traders typically interpret it.\n\n"
                        "Use an informative and educational tone and use slovak language. When referencing the name of the pattern use slovak language and then original english name in () after it.\n\n"
                        "Reference key price movements, support/resistance levels, and volume trends."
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
                {"type": "text", "text": "Here are the details of the detected pattern:"},
                {"type": "text", "text": json.dumps(pattern_summary, indent=4)}
            ]
        }
    ]

    try:
        completion = client.chat.completions.create(
            model="gpt-4o-mini",  # Using the latest model
            messages=messages,
        )
    except Exception as e:
        print(f"Error calling OpenAI API: {e}")
        return "Failed to generate AI explanation."

    return completion.choices[0].message.content


# If at least one bullish flag is detected, plot an example and generate an explanation
if bull_flags:
    pattern = bull_flags[0]  # Use the first detected bullish flag pattern
    print("Plotting the first bullish flag pattern...")
    plot_flag(yf_data, pattern, pad=10)

    # Prepare summary for AI explanation
    pattern_summary = {
    "ticker": ticker,
    "pattern_type": "bullish_flag",
    "base_price": float(pattern.base_y),  # Ensure float type
    "breakout_price": float(pattern.conf_y),  # Ensure float type
    "flag_width": int(pattern.flag_width),  # Ensure int type
    "flag_height": float(pattern.flag_height),  # Ensure float type
    "preceding_trend_percentage": float(((pattern.tip_y - pattern.base_y) / pattern.base_y) * 100),
    "volume_change_during_pattern": "+X%" if yf_data['volume'].pct_change().mean() > 0 else "-X%",
    "support_resistance_levels": [float(pattern.base_y), float(pattern.tip_y), float(pattern.conf_y)],
    "breakout_success": bool(pattern.conf_y > pattern.tip_y),  # ✅ Convert to standard Python boolean
    "post_breakout_movement": "+X%"  # Placeholder, can be calculated
    }

    # Call OpenAI API for explanation
    print("\nGenerating AI explanation...\n")
    explanation = explain_flag_pattern(pattern_summary)
    print(explanation)

else:
    print("No bullish flag patterns detected.")
