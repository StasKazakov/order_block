"""This module create all actual order blocks"""

import pandas as pd
from core.setings import db_filename, timeframes
import sqlite3

def actual_order_blocks(timeframe):

    with sqlite3.connect(db_filename, timeout=10, check_same_thread=False) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 10000;")
        conn.execute("PRAGMA journal_mode = WAL;")

        conn.execute("DELETE FROM orderblocks_all WHERE dataframe = ?", (timeframe,))
        all_records = []
        timeframe_table = f"check_order_blocks_{timeframe}"
        query = f"SELECT timestamp, high, low, type FROM {timeframe_table}"
        df = pd.read_sql(query, conn)
        
        # Append new columns.
        df['dataframe'] = timeframe
        df['currency'] = 'BTC/USDT'
        all_records.append(df)

        all_data = pd.concat(all_records, ignore_index=True)


        # Calculating size of order blocks.
        all_data['size'] = all_data.apply(
        lambda row: (row['high'] - row['low']) / row['high'] * 100 if row['type'] == 'buy' else (row['high'] - row['low']) / row['low'] * 100 
        if row['type'] == 'sell' else None, axis=1)
        
        all_data.to_sql('orderblocks_all', conn, if_exists='append', index=False)

        conn.commit()
        

if __name__ == "__main__":
    for timeframe in timeframes:
        actual_order_blocks(timeframe)