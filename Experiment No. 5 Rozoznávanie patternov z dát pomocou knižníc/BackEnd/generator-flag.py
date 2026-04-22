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
from flags_pennants import find_flags_pennants_trendline, plot_flag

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

# Main output folder and subfolders for each pattern type
output_folder = 'flags_and_pennants_30_samples_each'
subfolders = {
    "bull_flag": os.path.join(output_folder, "bull_flag"),
    "bear_flag": os.path.join(output_folder, "bear_flag"),
    "bull_pennant": os.path.join(output_folder, "bull_pennant"),
    "bear_pennant": os.path.join(output_folder, "bear_pennant")
}
for key in subfolders:
    os.makedirs(subfolders[key], exist_ok=True)

# Desired sample count for each pattern type
desired_samples = 30
bull_flag_count = 0
bear_flag_count = 0
bull_pennant_count = 0
bear_pennant_count = 0

# -------------------- Generator for Bullish Flag --------------------
while bull_flag_count < desired_samples:
    ticker = get_random_ticker()
    start_date, end_date = get_random_dates()

    yf_data = yf.download(ticker, start=start_date, end=end_date, auto_adjust=False)
    if yf_data.empty:
        continue

    # Preprocess: reset index, flatten columns, set datetime index
    yf_data.reset_index(inplace=True)
    if isinstance(yf_data.columns, pd.MultiIndex):
        yf_data.columns = [col[0].lower() for col in yf_data.columns]
    else:
        yf_data.rename(columns=lambda x: x.lower(), inplace=True)
    yf_data.set_index('date', inplace=True)

    try:
        yf_data = yf_data[['open', 'high', 'low', 'close', 'volume']]
    except KeyError:
        continue

    yf_data[['open', 'high', 'low', 'close']] = np.log(yf_data[['open', 'high', 'low', 'close']])
    close_prices = yf_data['close'].to_numpy()

    pattern_found = False
    pattern = None

    for order in range(20, 12, -1):
        if len(close_prices) <= order:
            continue
        try:
            bull_flags, bear_flags, bull_pennants, bear_pennants = find_flags_pennants_trendline(close_prices, order)
            print(f"(Bull Flag) Looking in {ticker} with order: {order}")
        except (AssertionError, IndexError):
            continue

        if bull_flags:
            print("FOUND bullish flag pattern")
            pattern = bull_flags[0]
            pattern_found = True
            break

    if pattern_found:
        bull_flag_count += 1
        dataset_folder = os.path.join(subfolders["bull_flag"], f'dataset_{bull_flag_count}')
        os.makedirs(dataset_folder, exist_ok=True)

        plt.style.use('default')
        plt.figure(figsize=(10,6))
        yf_data['close'].plot(title=f"{ticker} Daily Data {start_date} to {end_date}")
        plt.xlabel('Date')
        plt.ylabel('Log Price')
        plt.grid()
        plt.savefig(os.path.join(dataset_folder, 'chart_without_pattern.png'))
        plt.close()

        plot_flag(yf_data, pattern, pad=2, save_path=os.path.join(dataset_folder, 'chart_with_pattern.png'))

        stock_info = get_stock_info(ticker)
        pattern_summary = {
            "ticker": ticker,
            "pattern_type": "bullish_flag",
            "base_price": float(pattern.base_y),
            "breakout_price": float(pattern.conf_y),
            "flag_width": int(pattern.flag_width),
            "flag_height": float(pattern.flag_height),
            "preceding_trend_percentage": float(((pattern.tip_y - pattern.base_y) / pattern.base_y) * 100),
            "volume_change_during_pattern": "+X%" if yf_data['volume'].pct_change().mean() > 0 else "-X%",
            "support_resistance_levels": [float(pattern.base_y), float(pattern.tip_y), float(pattern.conf_y)],
            "breakout_success": bool(pattern.conf_y > pattern.tip_y),
            "post_breakout_movement": "+X%"
        }

        messages = [
            {
                "role": "system",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "You are an AI technical analysis educator. A flag pattern has been detected in a financial dataset. "
                            f"The stock under analysis is {ticker} ({stock_info['company_name']}), which operates in the {stock_info['sector']} sector.\n\n"
                            "Explain the significance of the detected flag pattern, its implications, and how traders typically interpret it.\n\n"
                            "Use an informative and educational tone in Slovak language. When referencing the name of the pattern, use the Slovak name and then the original English name in parentheses.\n\n"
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
        print(f"No bullish flag found for ticker {ticker}.")

# -------------------- Generator for Bearish Flag --------------------
while bear_flag_count < desired_samples:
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
    yf_data.set_index('date', inplace=True)

    try:
        yf_data = yf_data[['open', 'high', 'low', 'close', 'volume']]
    except KeyError:
        continue

    yf_data[['open', 'high', 'low', 'close']] = np.log(yf_data[['open', 'high', 'low', 'close']])
    close_prices = yf_data['close'].to_numpy()

    pattern_found = False
    pattern = None

    for order in range(20, 12, -1):
        if len(close_prices) <= order:
            continue
        try:
            bull_flags, bear_flags, bull_pennants, bear_pennants = find_flags_pennants_trendline(close_prices, order)
            print(f"(Bear Flag) Looking in {ticker} with order: {order}")
        except (AssertionError, IndexError):
            continue

        if bear_flags:
            print("FOUND bearish flag pattern")
            pattern = bear_flags[0]
            pattern_found = True
            break

    if pattern_found:
        bear_flag_count += 1
        dataset_folder = os.path.join(subfolders["bear_flag"], f'dataset_{bear_flag_count}')
        os.makedirs(dataset_folder, exist_ok=True)

        plt.style.use('default')
        plt.figure(figsize=(10,6))
        yf_data['close'].plot(title=f"{ticker} Daily Data {start_date} to {end_date}")
        plt.xlabel('Date')
        plt.ylabel('Log Price')
        plt.grid()
        plt.savefig(os.path.join(dataset_folder, 'chart_without_pattern.png'))
        plt.close()

        plot_flag(yf_data, pattern, pad=2, save_path=os.path.join(dataset_folder, 'chart_with_pattern.png'))

        stock_info = get_stock_info(ticker)
        pattern_summary = {
            "ticker": ticker,
            "pattern_type": "bearish_flag",
            "base_price": float(pattern.base_y),
            "breakout_price": float(pattern.conf_y),
            "flag_width": int(pattern.flag_width),
            "flag_height": float(pattern.flag_height),
            "preceding_trend_percentage": float(((pattern.tip_y - pattern.base_y) / pattern.base_y) * 100),
            "volume_change_during_pattern": "+X%" if yf_data['volume'].pct_change().mean() > 0 else "-X%",
            "support_resistance_levels": [float(pattern.base_y), float(pattern.tip_y), float(pattern.conf_y)],
            "breakout_success": bool(pattern.conf_y > pattern.tip_y),
            "post_breakout_movement": "+X%"
        }

        messages = [
            {
                "role": "system",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "You are an AI technical analysis educator. A flag pattern has been detected in a financial dataset. "
                            f"The stock under analysis is {ticker} ({stock_info['company_name']}), which operates in the {stock_info['sector']} sector.\n\n"
                            "Explain the significance of the detected flag pattern, its implications, and how traders typically interpret it.\n\n"
                            "Use an informative and educational tone in Slovak language. When referencing the name of the pattern, use the Slovak name and then the original English name in parentheses.\n\n"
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
        print(f"No bearish flag found for ticker {ticker}.")

# -------------------- Generator for Bullish Pennant --------------------
while bull_pennant_count < desired_samples:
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
    yf_data.set_index('date', inplace=True)

    try:
        yf_data = yf_data[['open', 'high', 'low', 'close', 'volume']]
    except KeyError:
        continue

    yf_data[['open', 'high', 'low', 'close']] = np.log(yf_data[['open', 'high', 'low', 'close']])
    close_prices = yf_data['close'].to_numpy()

    pattern_found = False
    pattern = None

    for order in range(20, 12, -1):
        if len(close_prices) <= order:
            continue
        try:
            bull_flags, bear_flags, bull_pennants, bear_pennants = find_flags_pennants_trendline(close_prices, order)
            print(f"(Bull Pennant) Looking in {ticker} with order: {order}")
        except (AssertionError, IndexError):
            continue

        if bull_pennants:
            print("FOUND bullish pennant pattern")
            pattern = bull_pennants[0]
            pattern_found = True
            break

    if pattern_found:
        bull_pennant_count += 1
        dataset_folder = os.path.join(subfolders["bull_pennant"], f'dataset_{bull_pennant_count}')
        os.makedirs(dataset_folder, exist_ok=True)

        plt.style.use('default')
        plt.figure(figsize=(10,6))
        yf_data['close'].plot(title=f"{ticker} Daily Data {start_date} to {end_date}")
        plt.xlabel('Date')
        plt.ylabel('Log Price')
        plt.grid()
        plt.savefig(os.path.join(dataset_folder, 'chart_without_pattern.png'))
        plt.close()

        plot_flag(yf_data, pattern, pad=2, save_path=os.path.join(dataset_folder, 'chart_with_pattern.png'))

        stock_info = get_stock_info(ticker)
        pattern_summary = {
            "ticker": ticker,
            "pattern_type": "bullish_pennant",
            "base_price": float(pattern.base_y),
            "breakout_price": float(pattern.conf_y),
            "flag_width": int(pattern.flag_width),
            "flag_height": float(pattern.flag_height),
            "preceding_trend_percentage": float(((pattern.tip_y - pattern.base_y) / pattern.base_y) * 100),
            "volume_change_during_pattern": "+X%" if yf_data['volume'].pct_change().mean() > 0 else "-X%",
            "support_resistance_levels": [float(pattern.base_y), float(pattern.tip_y), float(pattern.conf_y)],
            "breakout_success": bool(pattern.conf_y > pattern.tip_y),
            "post_breakout_movement": "+X%"
        }

        messages = [
            {
                "role": "system",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "You are an AI technical analysis educator. A pennant pattern has been detected in a financial dataset. "
                            f"The stock under analysis is {ticker} ({stock_info['company_name']}), which operates in the {stock_info['sector']} sector.\n\n"
                            "Explain the significance of the detected pennant pattern, its implications, and how traders typically interpret it.\n\n"
                            "Use an informative and educational tone in Slovak language. When referencing the name of the pattern, use the Slovak name and then the original English name in parentheses.\n\n"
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
        print(f"No bullish pennant found for ticker {ticker}.")

# -------------------- Generator for Bearish Pennant --------------------
while bear_pennant_count < desired_samples:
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

    pattern_found = False
    pattern = None

    for order in range(20, 12, -1):
        if len(price_array) <= order:
            continue
        try:
            bull_flags, bear_flags, bull_pennants, bear_pennants = find_flags_pennants_trendline(price_array, order)
            print(f"(Bear Pennant) Looking in {ticker} with order: {order}")
        except (AssertionError, IndexError):
            continue

        if bear_pennants:
            print("FOUND bearish pennant pattern")
            pattern = bear_pennants[0]
            pattern_found = True
            break

    if pattern_found:
        bear_pennant_count += 1
        dataset_folder = os.path.join(subfolders["bear_pennant"], f'dataset_{bear_pennant_count}')
        os.makedirs(dataset_folder, exist_ok=True)

        plt.style.use("default")
        plt.figure(figsize=(10,6))
        yf_data["close"].plot(title=f"{ticker} Daily Data {start_date} to {end_date}")
        plt.xlabel("Date")
        plt.ylabel("Log Price")
        plt.grid()
        plt.savefig(os.path.join(dataset_folder, "chart_without_pattern.png"))
        plt.close()

        plot_flag(yf_data, pattern, pad=2, save_path=os.path.join(dataset_folder, 'chart_with_pattern.png'))

        stock_info = get_stock_info(ticker)
        pattern_summary = {
            "ticker": ticker,
            "pattern_type": "bearish_pennant",
            "base_price": float(pattern.base_y),
            "breakout_price": float(pattern.conf_y),
            "flag_width": int(pattern.flag_width),
            "flag_height": float(pattern.flag_height),
            "preceding_trend_percentage": float(((pattern.tip_y - pattern.base_y) / pattern.base_y) * 100),
            "volume_change_during_pattern": "+X%" if yf_data['volume'].pct_change().mean() > 0 else "-X%",
            "support_resistance_levels": [float(pattern.base_y), float(pattern.tip_y), float(pattern.conf_y)],
            "breakout_success": bool(pattern.conf_y > pattern.tip_y),
            "post_breakout_movement": "+X%"
        }

        messages = [
            {
                "role": "system",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "You are an AI technical analysis educator. A pennant pattern has been detected in a financial dataset. "
                            f"The stock under analysis is {ticker} ({stock_info['company_name']}), which operates in the {stock_info['sector']} sector.\n\n"
                            "Explain the significance of the detected pennant pattern, its implications, and how traders typically interpret it.\n\n"
                            "Use an informative and educational tone in Slovak language. When referencing the name of the pattern, use the Slovak name and then the original English name in parentheses.\n\n"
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

        print(f"Bearish pennant dataset {bear_pennant_count} for {ticker} saved.")
    else:
        print(f"No bearish pennant pattern found for ticker {ticker}.")

print("Pattern detection and explanations completed.")
