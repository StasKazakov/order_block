""""This module defines the buy/sell order block type"""

import pandas as pd
from core.models import OrderCandle, Candle, OrderBlock
from core.setings import timeframes
import asyncio
from core.db import get_connection, close_connection


# Connecting to the database
async def check_order_block(timeframe):

    conn = await get_connection()

    try:
        await conn.execute(f"""
        CREATE TABLE IF NOT EXISTS check_order_blocks_{timeframe} (
            timestamp TIMESTAMP PRIMARY KEY,
            high REAL,
            low REAL,
            type TEXT
        )
        """)
        
        # Loading data from two tables into a DataFrame
        query_order_blocks = f"SELECT timestamp, open, high, low, close, volume FROM order_block_btc_{timeframe}"
        query_candles = f"SELECT timestamp, open, high, low, close, volume FROM btc_usdt_{timeframe}"

        # Выполняем асинхронный запрос
        rows_order_blocks = await conn.fetch(query_order_blocks)
        rows_candles = await conn.fetch(query_candles)

        # Преобразуем результат в DataFrame
        df_order_blocks = pd.DataFrame(rows_order_blocks, columns=["timestamp", "open", "high", "low", "close", "volume"])
        df_candles = pd.DataFrame(rows_candles, columns=["timestamp", "open", "high", "low", "close", "volume"])

        # Преобразуем timestamp в pandas datetime
        df_order_blocks["timestamp"] = pd.to_datetime(df_order_blocks["timestamp"])
        df_candles["timestamp"] = pd.to_datetime(df_candles["timestamp"])

        # Creating OrderBlock and Candle objects
        order_candles = [OrderCandle(row.timestamp, row.open, row.high, row.low, row.close, row.volume) for _, row in df_order_blocks.iterrows()]
        candles = [Candle(row.timestamp, row.open, row.high, row.low, row.close, row.volume) for _, row in df_candles.iterrows()]

        order_blocks = []  

        for order_candle in order_candles:
            prev_candles = [c for c in candles if c.timestamp < order_candle.timestamp][-5:]
            next_candles = [c for c in candles if c.timestamp > order_candle.timestamp][:5]
            window_candles = prev_candles + next_candles

            if len(next_candles) < 5:
                order_type = "Neutral"  
            else:
                
                window_highs = [c.high for c in window_candles]
                window_lows = [c.low for c in window_candles]

                # Logic for determining Buy/Sell
                if order_candle.low < min(window_lows):
                    order_type = "buy"
                elif order_candle.high > max(window_highs):
                    order_type = "sell"
                else:
                    order_type = "Neutral"

            order_blocks.append((order_candle.timestamp, order_type))


        # Assigning a type to each OrderCandle
        for oc in order_candles:
            for ob in order_blocks:
                if oc.timestamp == ob[0]:  
                    oc.type = ob[1]  
                    break

        # Creating OrderBlock only for Buy/Sell
        order_blocks = []
        for oc in order_candles:
            if oc.type == "buy":
                high = (oc.high + oc.low) / 2
                low = oc.low
            elif oc.type == "sell":
                high = oc.high
                low = (oc.high + oc.low) / 2
            else:
                continue  

            order_blocks.append(OrderBlock(oc.timestamp, high, low, oc.type))


        # Checking for order block breakouts
        order_blocks_to_remove = []

        for ob in order_blocks:
            if ob.type == "buy":
                
                if any(candle.low < ob.low for candle in candles if candle.timestamp > ob.timestamp):
                    order_blocks_to_remove.append(ob)
                
            elif ob.type == "sell":
                
                if any(candle.high > ob.high for candle in candles if candle.timestamp > ob.timestamp):
                    order_blocks_to_remove.append(ob)

        order_blocks = [ob for ob in order_blocks if ob not in order_blocks_to_remove]
        buy_order_blocks = [ob for ob in order_blocks if ob.type.lower() == "buy"]
        sell_order_blocks = [ob for ob in order_blocks if ob.type.lower() == "sell"]

        buy_order_blocks = buy_order_blocks[-5:]
        sell_order_blocks = sell_order_blocks[-5:]

        order_blocks = buy_order_blocks + sell_order_blocks

        order_blocks = order_blocks[-10:]

        # Creating a DataFrame from a list of order blocks
        order_blocks_df = pd.DataFrame.from_records(
            [(ob.timestamp, ob.high, ob.low, ob.type) for ob in order_blocks],
            columns=['timestamp', 'high', 'low', 'type']
        )

        # Writing order_blocks in database.
        records = [(ob.timestamp, ob.high, ob.low, ob.type) for ob in order_blocks]

        await conn.executemany(f"""
            INSERT INTO check_order_blocks_{timeframe} (timestamp, high, low, type)
            VALUES ($1, $2, $3, $4)
            ON CONFLICT (timestamp) DO NOTHING
        """, records)

    except Exception as e:
            print(f"⚠️ Error check_order_block_type {timeframe}: {e}")

    await close_connection(conn)

if __name__ == "__main__":
    for timeframe in timeframes:
        asyncio.run(check_order_block(timeframe))
    