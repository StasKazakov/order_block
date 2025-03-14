""""This module calculates orderblocks based on data from the database."""

import pandas as pd
from core.setings import timeframes
import asyncio
from core.db import get_connection, close_connection
from asyncpg.exceptions import PostgresError


# Get data from database.
async def calculate_order_blocks(timeframe):
    print(f"🔍 calculate_order_blocks started with timeframe: {timeframe}")

    conn = await get_connection()
    try: 
        timeframe_table = f"btc_usdt_{timeframe}" 
        query = f"SELECT timestamp, open, high, low, close, volume FROM {timeframe_table}"
        rows = await conn.fetch(query)

        df = pd.DataFrame(rows, columns=["timestamp", "open", "high", "low", "close", "volume"])

        df.insert(0, 'number', range(1, len(df) + 1))

        # Calculate the candle length
        df["candle_length"] = df["high"] - df["low"]

        # Find the longest candle in each rolling window of 5 candles
        df["max_candle"] = df["candle_length"].rolling(window=9, center=True, min_periods=1).max()

        # Keep only the rows where the candle length is the longest in the window
        df_longest_candles = df[df["candle_length"] == df["max_candle"]].drop(columns=["candle_length", "max_candle"])

        # Find the highest volume in each rolling window of 5 candles
        df["max_volume"] = df["volume"].rolling(window=9, center=True, min_periods=1).max()

        # Keep only the rows where the volume is the highest in the window
        df_max_volume = df[df["volume"] == df["max_volume"]].drop(columns=["max_volume"])
        order_block = df_longest_candles.merge(df_max_volume, on=["number", "timestamp", "open", "high", "low", "close", "volume"])

        # Create a list of indexes to remove
        indexes_to_remove = []

        # Iterate through all rows in order_block
        for i in range(1, len(order_block)):
            # Check the difference in numbers between the current and previous candlestick
            if abs(order_block.iloc[i]['number'] - order_block.iloc[i-1]['number']) < 5:
                # Compare the volumes of the two candlesticks
                if order_block.iloc[i]['volume'] < order_block.iloc[i-1]['volume']:
                    # If the volume of the current candlestick is smaller, add its index to the removal list
                    indexes_to_remove.append(i)
                else:
                    # If the volume of the previous candlestick is smaller, add its index to the removal list
                    indexes_to_remove.append(i-1)

        # Remove rows with the indexes that need to be deleted
        order_block = order_block.drop(indexes_to_remove)

        # Connect to the database
        create_table_query = f"""
        CREATE TABLE IF NOT EXISTS order_block_btc_{timeframe} (
            timestamp TIMESTAMP PRIMARY KEY,
            open REAL,
            high REAL,
            low REAL,
            close REAL,
            volume REAL
        )
        """
        await conn.execute(create_table_query)
        # Prepare records to insert
        order_block["timestamp"] = pd.to_datetime(order_block["timestamp"], unit="ms")
        records = order_block[["timestamp", "open", "high", "low", "close", "volume"]].values.tolist()

        # Insert data into the table
        await conn.executemany(f"""
            INSERT INTO order_block_btc_{timeframe} (timestamp, open, high, low, close, volume)
            VALUES($1, $2, $3, $4, $5, $6)
            ON CONFLICT (timestamp) DO NOTHING
        """, records)

    except Exception as e:
            print(f"⚠️ Error calculating order blocks {timeframe}: {e}")

    await close_connection(conn)

async def main():
    tasks = [calculate_order_blocks(timeframe) for timeframe in timeframes]
    await asyncio.gather(*tasks)

if __name__ == "__main__":
    asyncio.run(main())