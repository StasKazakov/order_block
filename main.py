"""This is a main module for launch progect."""
from tools.get_btc_futures_db import get_btc_futures_db
from core.setings import timeframes
from tools.calculate_order_blocks import calculate_order_blocks

def engine():
    # Get 500 candles from Binance and write in the database.
    get_btc_futures_db()
    # Calculeting order block without buy/sell
    for timeframe in timeframes:
        calculate_order_blocks(timeframe)

if __name__ == '__main__':
    engine()