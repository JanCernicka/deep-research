import yfinance as yf
import pandas as pd

# 1. Tokyo Nikkei Dow Chart (Weekly Line Chart)
# Date Range: 01/12/79 to 02/27/98
# Symbol: Nikkei 225 (Yahoo Finance ticker: ^N225)
nikkei_data = yf.download("^N225", start="1979-01-12", end="1998-02-27", interval="1wk")
nikkei_data.to_csv("Nikkei_1979_1998_weekly_data.csv")
print("Nikkei data saved to Nikkei_1979_1998_weekly_data.csv")

# 2. Gold, New York (Daily Line Chart)
# Date Range: 02/17/94 to 02/26/98
# Symbol: Gold futures (Yahoo Finance ticker: GC=F)
gold_data = yf.download("GC=F", start="1994-02-17", end="1998-02-26", interval="1d")
gold_data.to_csv("Gold_1994_1998_daily_data.csv")
print("Gold data saved to Gold_1994_1998_daily_data.csv")

# 3. Dow Industrials with Dow Transports (Dow Theory at Work)
# Date Range: 01/19/79 to 02/27/98
# Symbols: Dow Jones Industrial Average (DJI) and Dow Jones Transportation Average (DJT)
dow_data = yf.download(["^DJI", "^DJT"], start="1979-01-19", end="1998-02-27", interval="1mo")
dow_data.to_csv("Dow_Industrials_and_Transports_1979_1998_monthly_data.csv")
print("Dow Industrials and Transports data saved to Dow_Industrials_and_Transports_1979_1998_monthly_data.csv")

# 4. Dow Industrials with Dow Transports (Dow Theory Confirmations)
# Date Range: 03/17/94 to 02/27/98
# Symbols: Dow Jones Industrial Average (DJI) and Dow Jones Transportation Average (DJT)
dow_confirmations_data = yf.download(["^DJI", "^DJT"], start="1994-03-17", end="1998-02-27", interval="1d")
dow_confirmations_data.to_csv("Dow_Confirmations_1994_1998_daily_data.csv")
print("Dow Confirmations data saved to Dow_Confirmations_1994_1998_daily_data.csv")

# 5. Intel Corp Daily Bar Chart
# Date Range: 07/15/97 to 02/27/98
# Symbol: Intel Corp (Yahoo Finance ticker: INTC)
intel_data = yf.download("INTC", start="1997-07-15", end="1998-02-27", interval="1d")
intel_data.to_csv("Intel_1997_1998_daily_data.csv")
print("Intel data saved to Intel_1997_1998_daily_data.csv")

# 6. Intel Corp Daily Line Chart
# Date Range: 07/15/97 to 02/27/98
# Symbol: Intel Corp (Yahoo Finance ticker: INTC)
intel_line_data = yf.download("INTC", start="1997-07-15", end="1998-02-27", interval="1d")
intel_line_data.to_csv("Intel_Line_1997_1998_daily_data.csv")
print("Intel Line data saved to Intel_Line_1997_1998_daily_data.csv")

# 7. Intel Corp Point & Figure Chart
# Date Range: 07/17/97 to 02/26/98
# Symbol: Intel Corp (Yahoo Finance ticker: INTC)
intel_point_figure_data = yf.download("INTC", start="1997-07-17", end="1998-02-26", interval="1d")
intel_point_figure_data.to_csv("Intel_Point_Figure_1997_1998_daily_data.csv")
print("Intel Point & Figure data saved to Intel_Point_Figure_1997_1998_daily_data.csv")

# 8. Intel Corp Daily Candlestick Chart
# Date Range: 07/24/97 to 01/29/98
# Symbol: Intel Corp (Yahoo Finance ticker: INTC)
intel_candlestick_data = yf.download("INTC", start="1997-07-24", end="1998-01-29", interval="1d")
intel_candlestick_data.to_csv("Intel_Candlestick_1997_1998_daily_data.csv")
print("Intel Candlestick data saved to Intel_Candlestick_1997_1998_daily_data.csv")
