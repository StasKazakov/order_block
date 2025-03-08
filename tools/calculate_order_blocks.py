""""This module calculates orderblocks based on data from the database."""

import pandas as pd
from core.setings import timeframes
from core.setings import db_filename
import sqlite3

# Get data from database.
def calculate_order_blocks(timeframe):
    with sqlite3.connect(db_filename, timeout=10, check_same_thread=False) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 10000;")
        conn.execute("PRAGMA journal_mode = WAL;")
        
        timeframe_table = f"btc_usdt_{timeframe}" 
        query = f"SELECT timestamp, open, high, low, close, volume FROM {timeframe_table}"
        df = pd.read_sql(query, conn)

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
            timestamp INTEGER PRIMARY KEY,
            open REAL,
            high REAL,
            low REAL,
            close REAL,
            volume REAL
        )
        """
        conn.execute(create_table_query)
        order_block.to_sql(f"order_block_btc_{timeframe}", conn, if_exists="replace", index=False)


if __name__ == "__main__":
    for timeframe in timeframes:
        calculate_order_blocks(timeframe)