"""This is a main module for launch progect."""
import asyncio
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
import sys

# Need work on Windows, without have an error.
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())


async def engine():
    try:
    # Create mein tables
        await create_tables()

        print(f"✅ All tables created!")

        # Get 500 candles from Binance and write in the database.
        await get_btc_futures_db()

        print(f"✅ All futures candles successfully saved!")

        # Calculeting order block without buy/sell
        for timeframe in timeframes:
            await calculate_order_blocks(timeframe)
        
        print(f"✅ Order blocks calculated successfully!")

        # Checking order block buy or sell
        for timeframe in timeframes:
            await check_order_block(timeframe)
        
        print(f"✅ Order blocks checked successfull!")

        # Create table with all actual order blocks
        for timeframe in timeframes:
            await actual_order_blocks(timeframe)
        
        print(f"✅ Actual order blocks created successfull!")

        # Create table with closest order blocks.
        await get_closest_orderblocks()
        
        print(f"✅ Closest order blocks created successfull!")

        # Fetching current price online in other thread
        task_fetching_signals = asyncio.create_task(fetching_signals())
        
        print("♻️  Fetching current price...")

        # Get stochastic
        for timeframe in timeframes:
            await calculate_stoch(timeframe)
        
        print(f"✅ Calculated stoch successfull!")

        # Make table with actual status
        for timeframe in timeframes:
            await get_actual_status(timeframe)
        
        print(f"✅ Calculated actual status successfull!")

        # Calculating indicator
        
        async def calculate_indicator_periodically():
             while True:
                 for timeframe in timeframes:
                     await create_indicator(timeframe)
 
                 print(f"📈 Calculated indicator successfully!")
                 await asyncio.sleep(30)
 
        task_calculate_indicator = asyncio.create_task(calculate_indicator_periodically())
        
        for timeframe in timeframes:
            await create_indicator(timeframe)

        print(f"📈 Calculated indicator successfully!")
                
        # Fetching new candles
        task_append_new_candle = asyncio.create_task(append_new_candle())
        
        print("♻️  Fetching new candles...")

        while True:
            await asyncio.sleep(10)

    # Keep the main thread active until there is a keyboard interrupt (Ctrl+C)
    except asyncio.CancelledError:
        print("⛔ Async tasks were cancelled.")

    except KeyboardInterrupt:
        print("⛔ Fetching signals stopped manually.")

    finally:
        print("🔄 Cancelling background tasks...")

        tasks = []
        if "task_fetching_signals" in locals():
            task_fetching_signals.cancel()
            tasks.append(task_fetching_signals)
        if "task_append_new_candle" in locals():
            task_append_new_candle.cancel()
            tasks.append(task_append_new_candle)
        if "task_calculate_indicator" in locals():
            task_calculate_indicator.cancel()
            tasks.append(task_calculate_indicator)

        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        
        print("🚫 All tasks cancelled. Exiting...")


if __name__ == '__main__':
    try:
        asyncio.run(engine())
    except KeyboardInterrupt:
        print("⛔ Program stopped manually.")