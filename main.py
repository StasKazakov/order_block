"""This is a main module for launch progect."""
import threading
from tools.get_btc_futures_db import get_btc_futures_db
from core.setings import timeframes
from tools.calculate_order_blocks import calculate_order_blocks
from tools.check_order_block_type import check_order_block
from tools.actual_order_blocks import actual_order_blocks
from tools.closest_order_blocks import get_closest_orderblocks
from tools.fetching_signals import fetching_signals
from stochastic.stoch import calculate_stoch
from tools.actual_status import get_actual_status
from tools.indicator import create_indicator
from tools.append_new_candales_btc import append_new_candle
from tools.create_tables import create_tables


def engine():

    # Create mein tables
    create_tables()

    print(f"✅ All tables created")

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

    # Fetching current price online in other thread
    signal_thread = threading.Thread(target=fetching_signals, daemon=True)
    signal_thread.start()

    print("♻️  Fetching current price...")

    # Get stochastic
    for timeframe in timeframes:
        calculate_stoch(timeframe)
    
    print(f"✅ Calculated stoch successfull!")

    # Make table with actual status
    for timeframe in timeframes:
        get_actual_status(timeframe)
    
    print(f"✅ Calculated actual status successfull!")

    # Calculating indicator
    for timeframe in timeframes:
        create_indicator(timeframe)

    print(f"📈 Calculated indicator successfull!")

    # Fetching new candles
    candle_thread = threading.Thread(target=append_new_candle, daemon=True)
    candle_thread.start()

    print("♻️  Fetching new candles...")


    # Keep the main thread active until there is a keyboard interrupt (Ctrl+C)
    try:
        while True:
            pass
    except KeyboardInterrupt:
        print("⛔ Fetching signals stopped manually.")


if __name__ == '__main__':
    engine()