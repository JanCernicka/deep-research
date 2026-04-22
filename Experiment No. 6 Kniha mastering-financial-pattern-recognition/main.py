import	datetime
import	pytz
import	pandas	as	pd
import	MetaTrader5	as	mt5
import	numpy	as	np	

frame_H1	=	mt5.TIMEFRAME_H1
now	=	datetime.datetime.now()
assets	=	['EURUSD',	'USDCHF',	'GBPUSD',	'USDCAD',	'BTCUSD',	
										'ETHUSD',	'XAUUSD',	'XAGUSD',	'SP500m',	'UK100']

def get_quotes(time_frame, year=2005, month=1, day=1, asset="EURUSD"):
    if not mt5.initialize():
        print("initialize() failed, error code =", mt5.last_error())
        quit()

    timezone = pytz.timezone("Europe/Paris")
    time_from = datetime.datetime(year, month, day, tzinfo=timezone)
    time_to = datetime.datetime.now(timezone) + datetime.timedelta(days=1)

    rates = mt5.copy_rates_range(asset, time_frame, time_from, time_to)
    rates_frame = pd.DataFrame(rates)
    return rates_frame