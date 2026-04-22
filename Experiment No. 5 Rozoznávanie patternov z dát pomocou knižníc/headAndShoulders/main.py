import os
import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from openai import OpenAI
import json

# Import flag detection functions
from head_shoulders import find_hs_patterns, get_pattern_return, plot_hs

# OpenAI API Client
client = OpenAI()

# Set ticker and date range
ticker = 'DIS'
start_date='2018-08-21'
end_date = '2019-01-01'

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

plt.style.use('default')
plt.figure(figsize=(10, 6))
yf_data['close'].plot(title=f"{ticker} Daily Data {start_date} to {end_date}")
plt.xlabel('Date')
plt.ylabel('Log Price')
plt.grid()
plt.savefig('chart_without_pattern.png')
plt.close()

# Define order for local extremes detection
order = 4

# Run flag/pennant detection
hs_patterns, ihs_patterns = find_hs_patterns(close_prices, order, early_find=False)

# Print counts of detected patterns
print("Head and shoulders found:", len(hs_patterns))
print("Inverted head and shoulders found:", len(ihs_patterns))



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
def explain_head_and_shoulders_pattern(pattern_summary):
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
                        "You are an AI technical analysis educator. A head and shoulders pattern has been detected in a financial dataset. "
                        "Your job is to explain this pattern in the context of the provided market data.\n\n"
                        "The stock under analysis is {ticker} ({company_name}), which operates in the {sector} sector.\n\n"
                        "Explain the significance of the detected head and shoulders pattern, its implications, and how traders typically interpret it.\n\n"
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
if hs_patterns:
    pattern = hs_patterns[0]  # Use the first detected bullish flag pattern
    print("Plotting the first bullish flag pattern...")
    plot_hs(yf_data, pattern, pad=10)

    # Prepare summary for AI explanation
    pattern_summary = {
        "ticker": ticker,
        "pattern_type": (
            "hlava a ramená (head and shoulders)"
            if not pattern.inverted
            else "obratená hlava a ramená (inverted head and shoulders)"
        ),
        "left_shoulder_price": float(pattern.l_shoulder_p),
        "head_price": float(pattern.head_p),
        "right_shoulder_price": float(pattern.r_shoulder_p),
        "left_armpit_price": float(pattern.l_armpit_p),
        "right_armpit_price": float(pattern.r_armpit_p),
        "neck_start": float(pattern.neck_start),
        "neck_end": float(pattern.neck_end),
        "neck_slope": float(pattern.neck_slope),
        "head_width": float(pattern.head_width),
        "head_height": float(pattern.head_height),
        "pattern_r2": float(pattern.pattern_r2),
        "start_index": int(pattern.start_i),
        "breakout_index": int(pattern.break_i),
        "breakout_price": float(pattern.break_p),
        "support_resistance_levels": [
            float(pattern.l_shoulder_p),
            float(pattern.head_p),
            float(pattern.r_shoulder_p)
        ],
        "volume_change_during_pattern": (
            "+X%" if yf_data['volume'].pct_change().mean() > 0 else "-X%"
        ),
        "post_breakout_movement": "+X%"  # Placeholder; calculate as needed.
    }

    # Call OpenAI API for explanation
    print("\nGenerating AI explanation...\n")
    explanation = explain_head_and_shoulders_pattern(pattern_summary)
    print(explanation)

else:
    print("No head and shoulders patterns detected.")
