from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from contextlib import asynccontextmanager
import os
import io
import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
from pathlib import Path
import json
from openai import OpenAI

# Import flag detection functions - assuming these are in the same directory
from flags_pennants import find_flags_pennants_trendline, plot_flag
from head_shoulders import find_hs_patterns, get_pattern_return, plot_hs

# Initialize OpenAI client
client = OpenAI(api_key="")

# Global variables to store analysis results
analysis_results = {
    "initial_plot_path": "",
    "flag": {
        "has_pattern": False,
        "plot_path": "",
        "explanation": ""
    },
    "head_shoulders": {
        "has_pattern": False,
        "plot_path": "",
        "explanation": ""
    }
}

# Create images directory if it doesn't exist
images_dir = Path("images")
images_dir.mkdir(exist_ok=True)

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

# Function to generate initial stock data plot
def generate_stock_plot(ticker='AAPL', start_date='2020-01-01', end_date='2022-12-31'):
    # Download historical data
    yf_data = yf.download(ticker, start=start_date, end=end_date, auto_adjust=False)
    
    # Reset index to make 'Date' a column
    yf_data.reset_index(inplace=True)
    
    # Flatten Multi-Index Columns (if needed)
    if isinstance(yf_data.columns, pd.MultiIndex):
        yf_data.columns = [col[0].lower() for col in yf_data.columns]
    else:
        yf_data.rename(columns=lambda x: x.lower(), inplace=True)
    
    # Set the index to datetime
    yf_data.set_index('date', inplace=True)
    
    # Create a plot of the stock data
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(yf_data.index, yf_data['close'], label='Close Price')
    ax.set_title(f'{ticker} Stock Price ({start_date} to {end_date})')
    ax.set_xlabel('Date')
    ax.set_ylabel('Price')
    ax.grid(True)
    ax.legend()
    
    # Save the plot to a file
    plot_path = images_dir / f"{ticker}_stock_data.png"
    fig.savefig(plot_path, bbox_inches='tight')
    plt.close(fig)
    
    return yf_data, str(plot_path)

# Function to analyze stock data for flag patterns
def analyze_stock_data(yf_data, ticker='AAPL'):
    # Make a copy of the dataframe to avoid the SettingWithCopyWarning
    yf_data_copy = yf_data[['open', 'high', 'low', 'close', 'volume']].copy()
    
    # Apply log transformation using .loc to avoid the warning
    yf_data_copy.loc[:, ['open', 'high', 'low', 'close']] = np.log(yf_data_copy[['open', 'high', 'low', 'close']])
    
    # Convert close prices to NumPy array
    close_prices = yf_data_copy['close'].to_numpy()
    
    # Define order for local extremes detection
    order = 10
    
    # Run flag/pennant detection
    bull_flags, bear_flags, bull_pennants, bear_pennants = find_flags_pennants_trendline(close_prices, order)

    print(len(bull_flags))

    # Check if any bullish flags were found
    has_bull_flag = len(bull_flags) > 0
    
    # If a bullish flag is found, generate the flag plot and explanation
    flag_plot_path = ""
    explanation = ""
    
    if has_bull_flag:
        pattern = bull_flags[0]  # Use the first detected bullish flag
        
        # Generate flag plot - call plot_flag without save_path
        # Assuming plot_flag returns a figure or plots to the current figure
        fig = plot_flag(yf_data_copy, pattern, pad=100)
        
        # Save the figure manually
        flag_plot_path = str(images_dir / f"{ticker}_bull_flag.png")
        plt.savefig(flag_plot_path, bbox_inches='tight')
        plt.close(fig)  # Close the figure to free memory
        
        # Prepare summary for AI explanation
        pattern_summary = {
            "ticker": ticker,
            "pattern_type": "bullish_flag",
            "base_price": float(pattern.base_y),
            "breakout_price": float(pattern.conf_y),
            "flag_width": int(pattern.flag_width),
            "flag_height": float(pattern.flag_height),
            "preceding_trend_percentage": float(((pattern.tip_y - pattern.base_y) / pattern.base_y) * 100),
            "volume_change_during_pattern": "+X%" if yf_data_copy['volume'].pct_change().mean() > 0 else "-X%",
            "support_resistance_levels": [float(pattern.base_y), float(pattern.tip_y), float(pattern.conf_y)],
            "breakout_success": bool(pattern.conf_y > pattern.tip_y),
            "post_breakout_movement": "+X%"  # Placeholder, can be calculated
            
        }
        
        # Generate AI explanation
        explanation = explain_flag_pattern(pattern_summary)
    
    return has_bull_flag, flag_plot_path, explanation

def analyze_head_shoulders_data(yf_data, ticker='AAPL'):
    # Make a copy and transform the data as needed
    data_copy = yf_data[['open', 'high', 'low', 'close', 'volume']].copy()
    data_copy.loc[:, ['open', 'high', 'low', 'close']] = np.log(data_copy[['open', 'high', 'low', 'close']])
    close_prices = data_copy['close'].to_numpy()
    
    hs_plot_path = ""
    explanation = ""
    has_pattern = False
    pattern = None
    
    # Iterate over order values from 20 down to 10 until a pattern is found
    for order in range(20, 9, -1):  # 20, 19, ..., 10
        hs_patterns, ihs_patterns = find_hs_patterns(close_prices, order, early_find=False)
        print("HS PATTRNY NAJDENE:")
        print(len(hs_patterns))
        if len(hs_patterns) > 0:
            pattern = hs_patterns[0]  # use the first detected pattern
            has_pattern = True
            print(f"Pattern found using order {order}")
            break  # Exit the loop as soon as we find a pattern
    
    # If a pattern was found, create the plot and generate the explanation
    if has_pattern:
        fig = plot_hs(data_copy, pattern, pad=10)
        hs_plot_path = str(images_dir / f"{ticker}_hs_pattern.png")
        plt.savefig(hs_plot_path, bbox_inches='tight')
        plt.close(fig)
        
        # Build summary for OpenAI explanation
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
                "+X%" if data_copy['volume'].pct_change().mean() > 0 else "-X%"
            ),
            "post_breakout_movement": "+X%"  # Placeholder; calculate as needed
        }
        explanation = explain_head_and_shoulders_pattern(pattern_summary)
        
    return has_pattern, hs_plot_path, explanation



# Define lifespan context manager for startup/shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Generate the initial stock plot
    yf_data, plot_path = generate_stock_plot()
    analysis_results["initial_plot_path"] = plot_path

    # Run flag/pennant analysis (existing code)
    has_bull_flag, flag_plot_path, flag_explanation = analyze_stock_data(yf_data)
    analysis_results["flag"] = {
        "has_pattern": has_bull_flag,
        "plot_path": flag_plot_path,
        "explanation": flag_explanation
    }
    
    # Run head and shoulders analysis
    has_hs, hs_plot_path, hs_explanation = analyze_head_shoulders_data(yf_data)
    analysis_results["head_shoulders"] = {
        "has_pattern": has_hs,
        "plot_path": hs_plot_path,
        "explanation": hs_explanation
    }
    
    yield  # The app runs here
    # Optionally add cleanup code on shutdown


# Initialize FastAPI app with lifespan
app = FastAPI(lifespan=lifespan)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Your Next.js app URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root endpoint
@app.get("/")
def read_root():
    return {"message": "Stock Analysis API is running"}

# Endpoint to get the initial stock data plot
@app.get("/initial-plot")
def get_initial_plot():
    if os.path.exists(analysis_results["initial_plot_path"]):
        return FileResponse(analysis_results["initial_plot_path"])
    else:
        return JSONResponse(status_code=404, content={"error": "Initial plot not found"})

# Endpoint to analyze stock data and return results
@app.get("/analyze")
def analyze():
    flag_results = analysis_results.get("flag", {})
    if not flag_results.get("has_pattern", False):
        return JSONResponse(content={
            "has_pattern": False,
            "message": "No bullish flag patterns detected."
        })

    return JSONResponse(content={
        "has_pattern": True,
        "explanation": flag_results.get("explanation", "")
    })

@app.get("/flag-plot")
def get_flag_plot():
    flag_results = analysis_results.get("flag", {})
    if flag_results.get("has_pattern", False) and os.path.exists(flag_results.get("plot_path", "")):
        return FileResponse(flag_results.get("plot_path"))
    else:
        return JSONResponse(status_code=404, content={"error": "Flag plot not found or no bullish flag detected"})


# Endpoint for head and shoulders analysis
@app.get("/analyze-hs")
def analyze_hs():
    hs_data = analysis_results["head_shoulders"]
    if not hs_data["has_pattern"]:
        return JSONResponse(content={
            "has_pattern": False,
            "message": "No head and shoulders patterns detected."
        })
    
    return JSONResponse(content={
        "has_pattern": True,
        "explanation": hs_data["explanation"]
    })

# Endpoint to get the head and shoulders plot
@app.get("/hs-plot")
def get_hs_plot():
    hs_data = analysis_results["head_shoulders"]
    if hs_data["has_pattern"] and os.path.exists(hs_data["plot_path"]):
        return FileResponse(hs_data["plot_path"])
    else:
        return JSONResponse(status_code=404, content={"error": "Head and shoulders plot not found or no pattern detected"})


# Run the app
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)