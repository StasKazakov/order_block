"""This module fetching current price and writing data to database"""

import pandas as pd
from core.functions import get_current_price, refresh_order_block_after_broken
from core.setings import db_filename
import sqlite3
import time

def fetching_signals():

        while True:
            with sqlite3.connect(db_filename, timeout=30, check_same_thread=False) as conn:
                conn.row_factory = sqlite3.Row
                conn.execute("PRAGMA busy_timeout = 10000;")
                conn.execute("PRAGMA journal_mode = WAL;")
                cursor = conn.cursor()

                query = "SELECT * FROM closest_orderblocks"
                df_signals = pd.read_sql(query, conn)
                
                btc_current = get_current_price()
                btc_current_price = btc_current[0]
                btc_current_time = btc_current[1]

                df_signals['current_price'] = btc_current_price
                df_signals['time_price'] = btc_current_time
                df_signals['time_price'] = pd.to_datetime(df_signals['time_price'], unit='ms').dt.strftime('%Y-%m-%d %H:%M:%S')


                df_signals["signals"] = df_signals.apply(
                    lambda row: 1 if row["type"] == "buy" and btc_current_price < row["high"] else
                            -1 if row["type"] == "sell" and btc_current_price > row["low"] else 0,
                    axis=1
                )

                df_signals["signals"] = df_signals.apply(
                    lambda row: 11 if row["type"] == "buy" and btc_current_price < row["low"] else
                            -11 if row["type"] == "sell" and btc_current_price > row["high"] else
                            row["signals"] if "signals" in df_signals.columns else None, 
                    axis=1
                )
                
                broken_order_block_signals = df_signals[df_signals["signals"].isin([11, -11])]

                # Delete broken order block from closest orderblocks and orderblocks_all, and add new orderblock
                # from orderblocks_all to closest orderblocks.
                if not broken_order_block_signals.empty:
                    refresh_order_block_after_broken(broken_order_block_signals)

                for _, row in df_signals.iterrows():
                    cursor.execute("""
                        INSERT INTO signals (type, time_price, dataframe, high, low, current_price,  signals)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (row["type"], row["time_price"], row["dataframe"], row["high"], row["low"], row["current_price"], row["signals"]))


                # Function to delete dubles of a signal
                cursor.execute("""
                    DELETE FROM signals
                        WHERE id IN (
                            SELECT id FROM (
                                SELECT 
                                    id, 
                                    type, 
                                    signals, 
                                    dataframe,
                                    LAG(signals) OVER (PARTITION BY type, dataframe ORDER BY time_price) as prev_signal,
                                    LAG(dataframe) OVER (PARTITION BY type, dataframe ORDER BY time_price) as prev_dataframe
                                FROM signals
                            ) 
                            WHERE 
                                (signals = 0 AND prev_signal = 0) OR 
                                (signals = prev_signal AND dataframe = prev_dataframe)  
                )
                """)

                time.sleep(15)
                
            

if __name__ == "__main__":
    fetching_signals()
        