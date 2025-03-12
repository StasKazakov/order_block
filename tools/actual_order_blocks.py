"""This module create all actual order blocks"""

import pandas as pd
from core.setings import timeframes
import asyncio
from core.db import get_connection, close_connection


async def actual_order_blocks(timeframe):
    conn = await get_connection()

    try:
        query_check = "SELECT COUNT(*) FROM last_orderblocks WHERE dataframe = $1"
        count = await conn.fetchval(query_check, timeframe)
        
        # Если записи есть, удаляем их
        if count > 0:
            await conn.execute("DELETE FROM last_orderblocks WHERE dataframe = $1", timeframe)

        timeframe_table = f"check_order_blocks_{timeframe}"
        query = f"SELECT timestamp, high, low, type FROM {timeframe_table}"
        rows = await conn.fetch(query)
        df = pd.DataFrame(rows, columns=["timestamp", "high", "low", "type"])
        
        # Append new columns.
        df['dataframe'] = timeframe
        df['currency'] = 'BTC/USDT'
        
        # Calculating size of order blocks.
        # all_data['size'] = all_data.apply(
        # lambda row: (row['high'] - row['low']) / row['high'] * 100 if row['type'] == 'buy' else (row['high'] - row['low']) / row['low'] * 100 
        # if row['type'] == 'sell' else None, axis=1)

        def calculate_size(row):
            if row['type'] == 'buy':
                return (row['high'] - row['low']) / row['high'] * 100
            elif row['type'] == 'sell':
                return (row['high'] - row['low']) / row['low'] * 100
            else:
                return None
        
        df['size'] = df.apply(calculate_size, axis=1)
        
        # Insert data in database
        records = [(row['timestamp'], row['high'], row['low'], row['type'], row['dataframe'], row['currency'], row['size']) for _, row in df.iterrows()]
        
        await conn.executemany("""
            INSERT INTO last_orderblocks (timestamp, high, low, type, dataframe, currency, size)
            VALUES ($1, $2, $3, $4, $5, $6, $7)
        """, records)
    
    except Exception as e:
            print(f" Error fetching data for {timeframe}: {e}")

    await close_connection(conn)

    
if __name__ == "__main__":
    for timeframe in timeframes:
        asyncio.run(actual_order_blocks(timeframe))