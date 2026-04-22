import os
import random
import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg') 
import matplotlib.pyplot as plt
from openai import OpenAI
import json
from datetime import timedelta
from head_shoulders import find_hs_patterns, plot_hs  # Use your existing head & shoulders module

# OpenAI API Client
client = OpenAI()

# Function to get random dates within specified range
def get_random_dates(start_year=2015, end_year=2022):
    start = pd.Timestamp(f'{random.randint(start_year, end_year)}-{random.randint(1, 12)}-{random.randint(1, 28)}')
    end = start + timedelta(days=random.randint(300, 500))
    return start.strftime('%Y-%m-%d'), end.strftime('%Y-%m-%d')

# Function to fetch random stock ticker
def get_random_ticker():
    tickers = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'BA', 'META', 'NFLX', 'NVDA', 'JPM', 'V', 'WMT', 'DIS']
    return random.choice(tickers)

# Function to fetch stock info (name, sector)
def get_stock_info(ticker):
    stock = yf.Ticker(ticker)
    info = stock.info
    return {
        "ticker": ticker,
        "company_name": info.get("longName", ticker),
        "sector": info.get("sector", "Unknown")
    }

# Main output folders for datasets
output_folder_regular = 'hs_pattern_detection_results_regular'
output_folder_inverted = 'hs_pattern_detection_results_inversed'
os.makedirs(output_folder_regular, exist_ok=True)
os.makedirs(output_folder_inverted, exist_ok=True)

# Desired sample counts
desired_regular = 30
desired_inverted = 30

regular_count = 0
inverted_count = 0

# -------------------- Generator for Regular (Bearish) Head & Shoulders --------------------
while regular_count<desired_regular:
    # Continue until we have reached desired samples
    if regular_count >= desired_regular:
        break

    ticker = get_random_ticker()
    start_date, end_date = get_random_dates()

    # Download historical data from Yahoo Finance
    yf_data = yf.download(ticker, start=start_date, end=end_date, auto_adjust=False)
    if yf_data.empty:
        continue

    # Preprocess data: reset index, flatten columns, set index to datetime
    yf_data.reset_index(inplace=True)
    if isinstance(yf_data.columns, pd.MultiIndex):
        yf_data.columns = [col[0].lower() for col in yf_data.columns]
    else:
        yf_data.rename(columns=lambda x: x.lower(), inplace=True)
    yf_data.set_index('date', inplace=True)

    # Ensure required columns exist
    try:
        yf_data = yf_data[['open', 'high', 'low', 'close', 'volume']]
    except KeyError:
        continue

    # Apply logarithmic transformation on price columns
    yf_data[['open', 'high', 'low', 'close']] = np.log(yf_data[['open', 'high', 'low', 'close']])
    close_prices = yf_data['close'].to_numpy()

    pattern_found = False
    pattern = None

    # Try orders from 8 down to 4 (similar to flag generator style)
    for order in range(20, 12, -1):
        if len(close_prices) <= order:
            continue  # Skip if dataset is too short
        try:
            hs_patterns, ihs_patterns = find_hs_patterns(close_prices, order, early_find=False)
            print(f"(Regular) Looking in {ticker} with order: {order}")
        except (AssertionError, IndexError):
            continue

        # For regular HS, we look at hs_patterns list (not inverted)
        if hs_patterns:
            pattern = hs_patterns[0]
            pattern_found = True
            print("FOUND regular head and shoulders pattern.")
            break

    # Only create a dataset folder if a regular HS pattern is found
    if pattern_found:
        regular_count += 1
        dataset_folder = os.path.join(output_folder_regular, f'dataset_{regular_count}')
        os.makedirs(dataset_folder, exist_ok=True)

        # Save chart without pattern
        plt.style.use('default')
        plt.figure(figsize=(10, 6))
        yf_data['close'].plot(title=f"{ticker} Daily Data {start_date} to {end_date}")
        plt.xlabel('Date')
        plt.ylabel('Log Price')
        plt.grid()
        plt.savefig(os.path.join(dataset_folder, 'chart_without_pattern.png'))
        plt.close()

 
        plot_hs(yf_data, pattern, pad=2, save_path=os.path.join(dataset_folder, 'chart_with_pattern.png')) 
        

        # Prepare pattern summary (cast numpy types to native Python types)
        stock_info = get_stock_info(ticker)
        pattern_summary = {
            "ticker": ticker,
            "pattern_type": "head_and_shoulders",
            "l_shoulder": int(pattern.l_shoulder),
            "r_shoulder": int(pattern.r_shoulder),
            "l_armpit": int(pattern.l_armpit),
            "r_armpit": int(pattern.r_armpit),
            "head": int(pattern.head),
            "start_index": int(pattern.start_i),
            "break_index": int(pattern.break_i),
            "break_price": float(pattern.break_p),
            "neck_start": float(pattern.neck_start),
            "neck_end": float(pattern.neck_end),
            "neck_slope": float(pattern.neck_slope),
            "head_width": float(pattern.head_width),
            "head_height": float(pattern.head_height),
            "pattern_r2": float(pattern.pattern_r2),
            "bull": False
        }

        messages = [
            {
                "role": "system",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "You are an AI technical analysis educator. A head and shoulders pattern has been detected in a financial dataset. "
                            f"The stock under analysis is {ticker} ({stock_info['company_name']}), which operates in the {stock_info['sector']} sector.\n\n"
                            "Explain the significance of the detected head and shoulders pattern, its implications, and how traders typically interpret it.\n\n"
                            "Use an informative and educational tone in Slovak language. When referencing the pattern, use the Slovak name and then the original English name in parentheses.\n\n"
                            "Reference key price movements, support/resistance levels, and volume trends."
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
            explanation = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
            ).choices[0].message.content
        except Exception as e:
            print(f"Error calling OpenAI API: {e}")
            explanation = "Failed to generate AI explanation."

        with open(os.path.join(dataset_folder, 'pattern_explanation.txt'), 'w', encoding='utf-8') as f:
            f.write(explanation)

    else:
        print(f"No regular head and shoulders pattern found for dataset, ticker {ticker}.")

# -------------------- Generator for Inverted (Bullish) Head & Shoulders Patterns --------------------
while inverted_count<desired_inverted:
    if inverted_count >= desired_inverted:
        break

    ticker = get_random_ticker()
    start_date, end_date = get_random_dates()

    yf_data = yf.download(ticker, start=start_date, end=end_date, auto_adjust=False)
    if yf_data.empty:
        continue

    yf_data.reset_index(inplace=True)
    if isinstance(yf_data.columns, pd.MultiIndex):
        yf_data.columns = [col[0].lower() for col in yf_data.columns]
    else:
        yf_data.rename(columns=lambda x: x.lower(), inplace=True)
    yf_data.set_index("date", inplace=True)

    try:
        yf_data = yf_data[["open", "high", "low", "close", "volume"]]
    except KeyError:
        continue
    yf_data[["open", "high", "low", "close"]] = np.log(yf_data[["open", "high", "low", "close"]])
    price_array = yf_data["close"].to_numpy()

    hs_pattern = None
    pattern_found = False

    # Try orders from 8 down to 4
    for order in range(20, 12, -1):
        if len(price_array) <= order:
            continue
        try:
            hs_patterns, ihs_patterns = find_hs_patterns(price_array, order, early_find=False)
            print(f"(Inverted) Checking {ticker} with order {order}...")
        except (AssertionError, IndexError):
            continue
        # For inverted HS, we check the ihs_patterns list.
        if ihs_patterns:
            hs_pattern = ihs_patterns[0]
            pattern_found = True
            print("FOUND inverted head and shoulders pattern.")
            break

    if pattern_found:
        inverted_count += 1
        dataset_folder = os.path.join(output_folder_inverted, f'dataset_{inverted_count}')
        os.makedirs(dataset_folder, exist_ok=True)

        plt.style.use("default")
        plt.figure(figsize=(10, 6))
        yf_data["close"].plot(title=f"{ticker} Daily Data {start_date} to {end_date}")
        plt.xlabel("Date")
        plt.ylabel("Log Price")
        plt.grid()
        plt.savefig(os.path.join(dataset_folder, "chart_without_pattern.png"))
        plt.close()

        plot_hs(yf_data, hs_pattern, pad=2, save_path=os.path.join(dataset_folder, 'chart_with_pattern.png'))

        stock_info = get_stock_info(ticker)
        pattern_summary = {
            "ticker": ticker,
            "pattern_type": "inverted_head_and_shoulders",
            "l_shoulder": int(hs_pattern.l_shoulder),
            "r_shoulder": int(hs_pattern.r_shoulder),
            "l_armpit": int(hs_pattern.l_armpit),
            "r_armpit": int(hs_pattern.r_armpit),
            "head": int(hs_pattern.head),
            "start_index": int(hs_pattern.start_i),
            "break_index": int(hs_pattern.break_i),
            "break_price": float(hs_pattern.break_p),
            "neck_start": float(hs_pattern.neck_start),
            "neck_end": float(hs_pattern.neck_end),
            "neck_slope": float(hs_pattern.neck_slope),
            "head_width": float(hs_pattern.head_width),
            "head_height": float(hs_pattern.head_height),
            "pattern_r2": float(hs_pattern.pattern_r2),
            "bull": True
        }

        messages = [
            {
                "role": "system",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "You are an AI technical analysis educator. An inverted head and shoulders pattern has been detected in a financial dataset. "
                            f"The stock under analysis is {ticker} ({stock_info['company_name']}), which operates in the {stock_info['sector']} sector.\n\n"
                            "Explain the significance of the detected inverted head and shoulders pattern, its implications, and how traders typically interpret it.\n\n"
                            "Use an informative and educational tone in Slovak language. When referencing the pattern, use the Slovak name followed by the original English name in parentheses.\n\n"
                            "Reference key price movements, support/resistance levels, and volume trends."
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
            explanation = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
            ).choices[0].message.content
        except Exception as e:
            print(f"Error calling OpenAI API: {e}")
            explanation = "Failed to generate AI explanation."

        with open(os.path.join(dataset_folder, "pattern_explanation.txt"), "w", encoding="utf-8") as f:
            f.write(explanation)

        print(f"Inverted dataset {inverted_count} for {ticker} saved.")
    else:
        print(f"No inverted head and shoulders pattern found for ticker {ticker}.")

print("Pattern detection and explanations completed.")
