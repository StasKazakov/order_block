"""This module fetching current price and writing data to database"""

import pandas as pd
from core.functions import get_current_price, refresh_order_block_after_broken
import time
import asyncio
from core.db import get_connection, close_connection
import sys

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

async def fetching_signals():

        while True:
            conn = await get_connection()
            try:
                query = "SELECT * FROM closest_orderblocks"
                rows = await conn.fetch(query)
                df_signals = pd.DataFrame(rows, columns=["timestamp", "high", "low", "type", "dataframe", "currency", "size"])
                
                btc_current = await get_current_price()
                btc_current_price = btc_current[0]
                btc_current_time = btc_current[1]

                # Scip operation if get not valide price data.
                if not isinstance(btc_current_price, (int, float)):
                    continue

                df_signals['current_price'] = btc_current_price
                df_signals['time_price'] = btc_current_time
                df_signals['time_price'] = pd.to_datetime(df_signals['time_price'], unit='ms').dt.strftime('%Y-%m-%d %H:%M:%S')


                df_signals["signals"] = df_signals.apply(
                    lambda row: 1 if row["type"] == "buy" and btc_current_price < row["high"] else
                            -1 if row["type"] == "sell" and btc_current_price > row["low"] else 0,
                    axis=1
                )

                df_signals["signals"] = df_signals.apply(
                    lambda row: -11 if row["type"] == "buy" and btc_current_price < row["low"] else
                            11 if row["type"] == "sell" and btc_current_price > row["high"] else
                            row["signals"] if "signals" in df_signals.columns else None, 
                    axis=1
                )
                
                broken_order_block_signals = df_signals[df_signals["signals"].isin([-11, 11])]

                # Delete broken order block from closest orderblocks and last_orderblocks, and add new orderblock
                # from last_orderblocks to closest orderblocks.
                if not broken_order_block_signals.empty:
                    await refresh_order_block_after_broken(broken_order_block_signals)

                for _, row in df_signals.iterrows():
                    await conn.execute("""
                    INSERT INTO last_signals (type, time_price, dataframe, high, low, current_price, signals)
                    VALUES ($1, $2, $3, $4, $5, $6, $7)
                """, 
                    row["type"], row["time_price"], row["dataframe"], row["high"], row["low"], row["current_price"], row["signals"])


                # Function to delete dubles of a signal
                await conn.execute("""
                    DELETE FROM last_signals
                        WHERE id IN (
                            SELECT id FROM (
                                SELECT 
                                    id, 
                                    type, 
                                    signals, 
                                    dataframe,
                                    LAG(signals) OVER (PARTITION BY type, dataframe ORDER BY time_price) as prev_signal,
                                    LAG(dataframe) OVER (PARTITION BY type, dataframe ORDER BY time_price) as prev_dataframe
                                FROM last_signals
                            ) AS subquery 
                            WHERE 
                                (signals = 0 AND prev_signal = 0) OR 
                                (signals = prev_signal AND dataframe = prev_dataframe)  
                )
                """)

                
                time.sleep(15)
            except Exception as e:
                print(f"⚠️ Error fetching signals: {e}")
            finally:
                await close_connection(conn)

            await asyncio.sleep(30)

    
if __name__ == "__main__":
    asyncio.run(fetching_signals())
        