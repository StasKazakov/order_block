"""This is a main module for launch progect."""
from tools.get_btc_futures_db import get_btc_futures_db
from core.setings import timeframes
from tools.calculate_order_blocks import calculate_order_blocks
from tools.check_order_block_type import check_order_block
from tools.actual_order_blocks import actual_order_blocks
from tools.closest_order_blocks import get_closest_orderblocks
from tools.fetching_signals import fetching_signals

def engine():
    # Get 500 candles from Binance and write in the database.
    get_btc_futures_db()

    print(f"✅ All futures candles successfully saved")

    # Calculeting order block without buy/sell
    for timeframe in timeframes:
        calculate_order_blocks(timeframe)
    
    print(f"✅ Order blocks calculated successfully!")

    # Checking order block buy or sell
    for timeframe in timeframes:
        check_order_block(timeframe)
    
    print(f"✅ Order blocks checked successfull!")

    # Create table with all actual order blocks
    for timeframe in timeframes:
        actual_order_blocks(timeframe)
    
    print(f"✅ Actual order blocks created successfull!")

    # Create table with closest order blocks.
    get_closest_orderblocks()
    
    print(f"✅ Closest order blocks created successfull!")

    # Fetching current price online
    fetching_signals()
    
    print("Fetching current price...")


if __name__ == '__main__':
    engine()