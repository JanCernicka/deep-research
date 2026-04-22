import yfinance as yf
import pandas as pd

# Previous batch of charts

# 1. Tokyo Nikkei Dow Chart (Weekly Line Chart)
nikkei_data = yf.download("^N225", start="1979-01-12", end="1998-02-27", interval="1wk")
nikkei_data.to_csv("Nikkei_1979_1998_weekly_data.csv")
print("Nikkei data saved to Nikkei_1979_1998_weekly_data.csv")

# 2. Gold, New York (Daily Line Chart)
gold_data = yf.download("GC=F", start="1994-02-17", end="1998-02-26", interval="1d")
gold_data.to_csv("Gold_1994_1998_daily_data.csv")
print("Gold data saved to Gold_1994_1998_daily_data.csv")

# 3. Dow Industrials with Dow Transports (Dow Theory at Work)
dow_data = yf.download(["^DJI", "^DJT"], start="1979-01-19", end="1998-02-27", interval="1mo")
dow_data.to_csv("Dow_Industrials_and_Transports_1979_1998_monthly_data.csv")
print("Dow Industrials and Transports data saved to Dow_Industrials_and_Transports_1979_1998_monthly_data.csv")

# 4. Dow Industrials with Dow Transports (Dow Theory Confirmations)
dow_confirmations_data = yf.download(["^DJI", "^DJT"], start="1994-03-17", end="1998-02-27", interval="1d")
dow_confirmations_data.to_csv("Dow_Confirmations_1994_1998_daily_data.csv")
print("Dow Confirmations data saved to Dow_Confirmations_1994_1998_daily_data.csv")

# 5. Intel Corp Daily Bar Chart
intel_data = yf.download("INTC", start="1997-07-15", end="1998-02-27", interval="1d")
intel_data.to_csv("Intel_1997_1998_daily_data.csv")
print("Intel data saved to Intel_1997_1998_daily_data.csv")

# 6. Intel Corp Daily Line Chart
intel_line_data = yf.download("INTC", start="1997-07-15", end="1998-02-27", interval="1d")
intel_line_data.to_csv("Intel_Line_1997_1998_daily_data.csv")
print("Intel Line data saved to Intel_Line_1997_1998_daily_data.csv")

# 7. Intel Corp Point & Figure Chart
intel_point_figure_data = yf.download("INTC", start="1997-07-17", end="1998-02-26", interval="1d")
intel_point_figure_data.to_csv("Intel_Point_Figure_1997_1998_daily_data.csv")
print("Intel Point & Figure data saved to Intel_Point_Figure_1997_1998_daily_data.csv")

# 8. Intel Corp Daily Candlestick Chart
intel_candlestick_data = yf.download("INTC", start="1997-07-24", end="1998-01-29", interval="1d")
intel_candlestick_data.to_csv("Intel_Candlestick_1997_1998_daily_data.csv")
print("Intel Candlestick data saved to Intel_Candlestick_1997_1998_daily_data.csv")


# New batch of charts

# 9. Treasury Bonds 06/98 Line Chart
treasury_data = yf.download("^IRX", start="1997-05-23", end="1998-02-24", interval="1d")
treasury_data.to_csv("Treasury_Bonds_1997_1998_daily_data.csv")
print("Treasury Bonds data saved to Treasury_Bonds_1997_1998_daily_data.csv")

# 10. US Dollar Index Weekly Bar Chart
usd_data = yf.download("DX-Y.NYB", start="1992-06-05", end="1998-02-27", interval="1wk")
usd_data.to_csv("USD_Index_1992_1998_weekly_data.csv")
print("US Dollar Index data saved to USD_Index_1992_1998_weekly_data.csv")

# 11. US Dollar Index Monthly Bar Chart
usd_monthly_data = yf.download("DX-Y.NYB", start="1982-08-31", end="1998-02-27", interval="1mo")
usd_monthly_data.to_csv("USD_Index_1982_1998_monthly_data.csv")
print("US Dollar Index Monthly data saved to USD_Index_1982_1998_monthly_data.csv")

# 12. Dow 20 Bonds Daily Line Chart
dow_bonds_data = yf.download("^DJCB20", start="1994-03-17", end="1998-02-27", interval="1d")
dow_bonds_data.to_csv("Dow_20_Bonds_1994_1998_daily_data.csv")
print("Dow 20 Bonds data saved to Dow_20_Bonds_1994_1998_daily_data.csv")

# 13. Dow Industrials - Three Degrees of Trend
dow_trend_data = yf.download("^DJI", start="1995-12-08", end="1997-11-28", interval="1d")
dow_trend_data.to_csv("Dow_Industrials_1995_1997_daily_data.csv")
print("Dow Industrials (Three Degrees of Trend) data saved to Dow_Industrials_1995_1997_daily_data.csv")

# 14. Pacific High Tech Index Daily Bar Chart
pacific_tech_data = yf.download("^NDXT", start="1997-08-22", end="1998-02-27", interval="1d")
pacific_tech_data.to_csv("Pacific_High_Tech_1997_1998_daily_data.csv")
print("Pacific High Tech data saved to Pacific_High_Tech_1997_1998_daily_data.csv")

# 15. Nasdaq 100 Index Daily Bar Chart
nasdaq_100_data = yf.download("^NDX", start="1996-12-19", end="1998-02-27", interval="1d")
nasdaq_100_data.to_csv("Nasdaq_100_1996_1998_daily_data.csv")
print("Nasdaq 100 Index data saved to Nasdaq_100_1996_1998_daily_data.csv")


# 16. Phlx Kbw Bank Index (Weekly Bar Chart)
# Date Range: 12/22/95 to 02/27/98
# Symbol: Philadelphia KBW Bank Index (Yahoo Finance ticker: ^BKX)
kbw_bank_data = yf.download("^BKX", start="1995-12-22", end="1998-02-27", interval="1wk")
kbw_bank_data.to_csv("KBW_Bank_1995_1998_weekly_data.csv")
print("KBW Bank Index data saved to KBW_Bank_1995_1998_weekly_data.csv")

# 17. Us Dollar Index (Daily Bar Chart)
# Date Range: 10/14/97 to 02/27/98
# Symbol: US Dollar Index (Yahoo Finance ticker: DX-Y.NYB)
usd_index_data = yf.download("DX-Y.NYB", start="1997-10-14", end="1998-02-27", interval="1d")
usd_index_data.to_csv("USD_Index_1997_1998_daily_data.csv")
print("USD Index data saved to USD_Index_1997_1998_daily_data.csv")

# 18. Russell 2000 Index (Daily Bar Chart with Fan Lines)
# Date Range: 08/22/97 to 02/27/98
# Symbol: Russell 2000 Index (Yahoo Finance ticker: ^RUT)
russell_2000_data = yf.download("^RUT", start="1997-08-22", end="1998-02-27", interval="1d")
russell_2000_data.to_csv("Russell_2000_1997_1998_daily_data.csv")
print("Russell 2000 Index data saved to Russell_2000_1997_1998_daily_data.csv")

# 19. S&P 500 Stock Index (Weekly Bar Chart)
# Date Range: 08/05/94 to 02/27/98
# Symbol: S&P 500 Index (Yahoo Finance ticker: ^GSPC)
sp500_trend_data = yf.download("^GSPC", start="1994-08-05", end="1998-02-27", interval="1wk")
sp500_trend_data.to_csv("SP500_Trendlines_1994_1998_weekly_data.csv")
print("S&P 500 Trendlines data saved to SP500_Trendlines_1994_1998_weekly_data.csv")

# 20. Dow Industrials (Retracement Levels)
# Date Range: 03/12/97 to 02/09/98
# Symbol: Dow Jones Industrial Average (Yahoo Finance ticker: ^DJI)
dow_retracement_data = yf.download("^DJI", start="1997-03-12", end="1998-02-09", interval="1d")
dow_retracement_data.to_csv("Dow_Retracements_1997_1998_daily_data.csv")
print("Dow Industrials Retracements data saved to Dow_Retracements_1997_1998_daily_data.csv")

# 21. Dow Industrials (Internal Trendline)
# Date Range: 08/10/95 to 07/31/97
# Symbol: Dow Jones Industrial Average (Yahoo Finance ticker: ^DJI)
dow_internal_trend_data = yf.download("^DJI", start="1995-08-10", end="1997-07-31", interval="1d")
dow_internal_trend_data.to_csv("Dow_Internal_Trendline_1995_1997_daily_data.csv")
print("Dow Industrials Internal Trendline data saved to Dow_Internal_Trendline_1995_1997_daily_data.csv")

# 22. Dow Industrials (Upside Reversal Day)
# Date Range: 05/29/97 to 02/25/98
# Symbol: Dow Jones Industrial Average (Yahoo Finance ticker: ^DJI)
dow_reversal_volume_data = yf.download("^DJI", start="1997-05-29", end="1998-02-25", interval="1d")
dow_reversal_volume_data.to_csv("Dow_Upside_Reversal_1997_1998_daily_data.csv")
print("Dow Industrials Upside Reversal Day data saved to Dow_Upside_Reversal_1997_1998_daily_data.csv")

# 23. Applied Materials (Exhaustion and Measuring Gaps)
# Date Range: 05/29/97 to 02/24/98
# Symbol: Applied Materials Inc. (Yahoo Finance ticker: AMAT)
amat_data = yf.download("AMAT", start="1997-05-29", end="1998-02-24", interval="1d")
amat_data.to_csv("AMAT_1997_1998_gap_analysis.csv")
print("Applied Materials data saved to AMAT_1997_1998_gap_analysis.csv")

# 24. Placer Dome (Island Reversal Top)
# Date Range: 08/25/97 to 12/12/97
# Symbol: Placer Dome Inc. (Yahoo Finance ticker: PDG.TO)
placer_dome_data = yf.download("PDG.TO", start="1997-08-25", end="1997-12-12", interval="1d")
placer_dome_data.to_csv("Placer_Dome_1997_reversal.csv")
print("Placer Dome data saved to Placer_Dome_1997_reversal.csv")

# 25. Nike Inc. (Head and Shoulders Top)
# Date Range: 07/14/95 to 01/02/98
# Symbol: Nike Inc (NKE)
nike_data = yf.download("NKE", start="1995-07-14", end="1998-01-02", interval="1wk")
nike_data.to_csv("Nike_1995_1998_weekly_data.csv")
print("Nike data saved to Nike_1995_1998_weekly_data.csv")

# 26. Forest Labs Inc (Head and Shoulders Bottom)
# Date Range: 07/14/95 to 01/02/98
# Symbol: Forest Labs (FRX)
forest_data = yf.download("FRX", start="1995-07-14", end="1998-01-02", interval="1wk")
forest_data.to_csv("Forest_1995_1998_weekly_data.csv")
print("Forest Labs data saved to Forest_1995_1998_weekly_data.csv")

# 27. Kaufman & Broad Home (Triple Bottom)
# Date Range: 08/13/93 to 01/02/98
# Symbol: Kaufman & Broad Home (KBH)
kaufman_data = yf.download("KBH", start="1993-08-13", end="1998-01-02", interval="1wk")
kaufman_data.to_csv("Kaufman_1993_1998_weekly_data.csv")
print("Kaufman & Broad Home data saved to Kaufman_1993_1998_weekly_data.csv")

# 28. United Technologies (Double Bottom)
# Date Range: 08/14/97 to 02/20/98
# Symbol: United Technologies (UTX)
united_tech_data = yf.download("UTX", start="1997-08-14", end="1998-02-20", interval="1d")
united_tech_data.to_csv("United_Tech_1997_1998_daily_data.csv")
print("United Technologies data saved to United_Tech_1997_1998_daily_data.csv")

# 29. Applied Materials (Double Top)
# Date Range: 05/19/97 to 01/02/98
# Symbol: Applied Materials (AMAT)
applied_materials_data = yf.download("AMAT", start="1997-05-19", end="1998-01-02", interval="1d")
applied_materials_data.to_csv("Applied_Materials_1997_1998_daily_data.csv")
print("Applied Materials data saved to Applied_Materials_1997_1998_daily_data.csv")

# 30. Nasdaq Composite Index (Double Bottom)
# Date Range: 07/15/97 to 02/27/98
# Symbol: Nasdaq Composite Index (^IXIC)
nasdaq_data = yf.download("^IXIC", start="1997-07-15", end="1998-02-27", interval="1d")
nasdaq_data.to_csv("Nasdaq_Composite_1997_1998_daily_data.csv")
print("Nasdaq Composite Index data saved to Nasdaq_Composite_1997_1998_daily_data.csv")

# 31. Morgan JP & Co Inc (False Breakout)
# Date Range: 08/14/97 to 01/29/98
# Symbol: JP Morgan (JPM)
jpmorgan_data = yf.download("JPM", start="1997-08-14", end="1998-01-29", interval="1d")
jpmorgan_data.to_csv("JPMorgan_1997_1998_daily_data.csv")
print("JP Morgan data saved to JPMorgan_1997_1998_daily_data.csv")

# 32. Bristol Myers Squibb (Rounding Bottom)
# Date Range: 03/30/90 to 12/31/97
# Symbol: Bristol Myers Squibb (BMY)
bristol_data = yf.download("BMY", start="1990-03-30", end="1997-12-31", interval="1mo")
bristol_data.to_csv("Bristol_Myers_1990_1997_monthly_data.csv")
print("Bristol Myers Squibb data saved to Bristol_Myers_1990_1997_monthly_data.csv")

# 33. Micron Technology Inc (V-Reversal)
# Date Range: 02/04/97 to 12/31/97
# Symbol: Micron Technology (MU)
micron_data = yf.download("MU", start="1997-02-04", end="1997-12-31", interval="1d")
micron_data.to_csv("Micron_Technology_1997_daily_data.csv")
print("Micron Technology data saved to Micron_Technology_1997_daily_data.csv")

# 34. Dell Computer Corp (Daily Bar Chart)
# Date Range: 05/29/97 to 02/24/98
# Symbol: Dell Computer Corp (Yahoo Finance ticker: DELL)
dell_data = yf.download("DELL", start="1997-05-29", end="1998-02-24", interval="1d")
dell_data.to_csv("Dell_1997_1998_daily_data.csv")
print("Dell data saved to Dell_1997_1998_daily_data.csv")

# 35. Dow Transportation (Daily Bar Chart)
# Date Range: 07/02/97 to 02/18/98
# Symbol: Dow Transportation (Yahoo Finance ticker: ^DJT)
dow_transport_data = yf.download("^DJT", start="1997-07-02", end="1998-02-18", interval="1d")
dow_transport_data.to_csv("Dow_Transport_1997_1998_daily_data.csv")
print("Dow Transportation data saved to Dow_Transport_1997_1998_daily_data.csv")

# 36. Du Pont E I De Nemour (Daily Bar Chart)
# Date Range: 06/17/97 to 10/29/97
# Symbol: Du Pont E I De Nemour (Yahoo Finance ticker: DD)
dupont_data = yf.download("DD", start="1997-06-17", end="1997-10-29", interval="1d")
dupont_data.to_csv("DuPont_1997_daily_data.csv")
print("Du Pont E I De Nemour data saved to DuPont_1997_daily_data.csv")

# 37. International Paper C (Daily Bar Chart)
# Date Range: 03/31/97 to 07/18/97
# Symbol: International Paper C (Yahoo Finance ticker: IP)
international_paper_data = yf.download("IP", start="1997-03-31", end="1997-07-18", interval="1d")
international_paper_data.to_csv("International_Paper_1997_daily_data.csv")
print("International Paper data saved to International_Paper_1997_daily_data.csv")

# 38. Caterpillar Inc (Daily Bar Chart)
# Date Range: 04/08/97 to 12/31/97
# Symbol: Caterpillar Inc (Yahoo Finance ticker: CAT)
caterpillar_data = yf.download("CAT", start="1997-04-08", end="1997-12-31", interval="1d")
caterpillar_data.to_csv("Caterpillar_1997_daily_data.csv")
print("Caterpillar data saved to Caterpillar_1997_daily_data.csv")

# 44. Commodity Research Bureau (Daily Bar Chart)
# Date Range: 02/18/97 to 01/15/98
# Symbol: Commodity Research Bureau Index (Yahoo Finance ticker: CRBQ)
crb_data = yf.download("CRBQ", start="1997-02-18", end="1998-01-15", interval="1d")
crb_data.to_csv("CRB_Index_1997_1998_daily_data.csv")
print("CRB Index data saved to CRB_Index_1997_1998_daily_data.csv")

# 45. Compaq Computer Corp (Daily Bar Chart)
# Date Range: 10/09/96 to 05/27/97
# Symbol: Compaq Computer Corp (Yahoo Finance ticker: CPQ)
cpq_data = yf.download("CPQ", start="1996-10-09", end="1997-05-27", interval="1d")
cpq_data.to_csv("Compaq_1996_1997_daily_data.csv")
print("Compaq data saved to Compaq_1996_1997_daily_data.csv")

# 46. Procter & Gamble Co (Daily Bar Chart)
# Date Range: 03/17/97 to 02/12/98
# Symbol: Procter & Gamble Co (Yahoo Finance ticker: PG)
pg_data = yf.download("PG", start="1997-03-17", end="1998-02-12", interval="1d")
pg_data.to_csv("Procter_Gamble_1997_1998_daily_data.csv")
print("Procter & Gamble data saved to Procter_Gamble_1997_1998_daily_data.csv")

# 47. General Motors Corp (Daily Bar Chart)
# Date Range: 10/17/96 to 09/16/97
# Symbol: General Motors Corp (Yahoo Finance ticker: GM)
gm_data = yf.download("GM", start="1996-10-17", end="1997-09-16", interval="1d")
gm_data.to_csv("GM_1996_1997_daily_data.csv")
print("GM data saved to GM_1996_1997_daily_data.csv")

# 48. Black & Decker Corp (Daily Bar Chart)
# Date Range: 09/15/97 to 02/27/98
# Symbol: Black & Decker Corp (Yahoo Finance ticker: BDK)
bdk_data = yf.download("BDK", start="1997-09-15", end="1998-02-27", interval="1d")
bdk_data.to_csv("Black_Decker_1997_1998_daily_data.csv")
print("Black & Decker data saved to Black_Decker_1997_1998_daily_data.csv")

# 49. Crude Oil, Light (Daily Futures)
# Date Range: 12/26/97 to 02/27/98
# Symbol: Crude Oil, Light May 1998 (Yahoo Finance ticker: CL=F)
crude_oil_data = yf.download("CL=F", start="1997-12-26", end="1998-02-27", interval="1d")
crude_oil_data.to_csv("Crude_Oil_Light_1997_1998_daily_data.csv")
print("Crude Oil data saved to Crude_Oil_Light_1997_1998_daily_data.csv")

# 50. McDonald's Corp (Daily Bar Chart)
# Date Range: 10/27/97 to 02/18/98
# Symbol: McDonald's Corp (Yahoo Finance ticker: MCD)
mcd_data = yf.download("MCD", start="1997-10-27", end="1998-02-18", interval="1d")
mcd_data.to_csv("McDonalds_1997_1998_daily_data.csv")
print("McDonald's data saved to McDonalds_1997_1998_daily_data.csv")

# 51. Intel Corp (Daily Bar Chart)
# Date Range: 12/23/97 to 02/24/98
# Symbol: Intel Corp (Yahoo Finance ticker: INTC)
intc_data = yf.download("INTC", start="1997-12-23", end="1998-02-24", interval="1d")
intc_data.to_csv("Intel_1997_1998_daily_data.csv")
print("Intel data saved to Intel_1997_1998_daily_data.csv")

# 52. Compaq Computer Corp (Daily Bar Chart - Triangle)
# Date Range: 06/27/97 to 12/31/97
# Symbol: Compaq Computer Corp (Yahoo Finance ticker: CPQ)
cpq_triangle_data = yf.download("CPQ", start="1997-06-27", end="1997-12-31", interval="1d")
cpq_triangle_data.to_csv("Compaq_Triangle_1997_daily_data.csv")
print("Compaq data (Triangle) saved to Compaq_Triangle_1997_daily_data.csv")

# 53. Compaq Computer Corp (Daily Bar Chart - On Balance Volume)
# Date Range: 05/19/97 to 12/31/97
# Symbol: Compaq Computer Corp (Yahoo Finance ticker: CPQ)
cpq_obv_data = yf.download("CPQ", start="1997-05-19", end="1997-12-31", interval="1d")
cpq_obv_data.to_csv("Compaq_OBV_1997_daily_data.csv")
print("Compaq data (On Balance Volume) saved to Compaq_OBV_1997_daily_data.csv")

# 54. Intel Corp (Daily Bar Chart - Bearish Divergence)
# Date Range: 01/24/97 to 12/22/97
# Symbol: Intel Corp (Yahoo Finance ticker: INTC)
intc_bearish_divergence_data = yf.download("INTC", start="1997-01-24", end="1997-12-22", interval="1d")
intc_bearish_divergence_data.to_csv("Intel_Bearish_Divergence_1997_daily_data.csv")
print("Intel data (Bearish Divergence) saved to Intel_Bearish_Divergence_1997_daily_data.csv")

# 55. McDonald's Corp (Daily Bar Chart - OBV Line)
# Date Range: 03/31/97 to 02/26/98
# Symbol: McDonald's Corp (Yahoo Finance ticker: MCD)
mcd_obv_line_data = yf.download("MCD", start="1997-03-31", end="1998-02-26", interval="1d")
mcd_obv_line_data.to_csv("McDonalds_OBV_Line_1997_1998_daily_data.csv")
print("McDonald's data (OBV Line) saved to McDonalds_OBV_Line_1997_1998_daily_data.csv")

# 56. Silver (Daily Futures - Rising Open Interest)
# Date Range: 11/11/97 to 02/20/98
# Symbol: Silver Mar 1998 (Yahoo Finance ticker: SI=F)
silver_data = yf.download("SI=F", start="1997-11-11", end="1998-02-20", interval="1d")
silver_data.to_csv("Silver_Rising_Open_Interest_1997_1998_daily_data.csv")
print("Silver data (Rising Open Interest) saved to Silver_Rising_Open_Interest_1997_1998_daily_data.csv")

# 57. Gold (Daily Futures - Open Interest)
# Date Range: 12/12/97 to 02/20/98
# Symbol: Gold Apr 1998 (Yahoo Finance ticker: GC=F)
gold_data = yf.download("GC=F", start="1997-12-12", end="1998-02-20", interval="1d")
gold_data.to_csv("Gold_Open_Interest_1997_1998_daily_data.csv")
print("Gold data (Open Interest) saved to Gold_Open_Interest_1997_1998_daily_data.csv")

# 58. Copper High Grade (Daily Futures - Falling Prices and Rising Open Interest)
# Date Range: 03/26/97 to 02/25/98
# Symbol: Copper High Grade Mar 1998 (Yahoo Finance ticker: HG=F)
copper_data = yf.download("HG=F", start="1997-03-26", end="1998-02-25", interval="1d")
copper_data.to_csv("Copper_Falling_Prices_Rising_Open_Interest_1997_1998_daily_data.csv")
print("Copper data (Falling Prices and Rising Open Interest) saved to Copper_Falling_Prices_Rising_Open_Interest_1997_1998_daily_data.csv")

# 59. Coffee 1600 (Weekly Futures - Coffee Blowoffs)
# Date Range: 10/08/93 to 02/27/98
# Symbol: Coffee (Yahoo Finance ticker: KC=F)
coffee_data = yf.download("KC=F", start="1993-10-08", end="1998-02-27", interval="1wk")
coffee_data.to_csv("Coffee_Blowoffs_1993_1998_weekly_data.csv")
print("Coffee Blowoffs data saved to Coffee_Blowoffs_1993_1998_weekly_data.csv")

# 60. S&P 500 (Weekly Chart)
# Date Range: 10/01/95 to 04/01/98
# Symbol: S&P 500 (Yahoo Finance ticker: ^GSPC)
sp500_data = yf.download("^GSPC", start="1995-10-01", end="1998-04-01", interval="1wk")
sp500_data.to_csv("SP500_1995_1998_weekly_data.csv")
print("S&P 500 data saved to SP500_1995_1998_weekly_data.csv")