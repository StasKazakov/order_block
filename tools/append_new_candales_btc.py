import ccxt
import pandas as pd
from core.setings import timeframes, currency_pair, table_names, db_filename
from core.functions import refresh_order_block_after_new_candle
from stochastic.stoch import calculate_stoch
from core.db import get_connection, close_connection
import asyncio

async def append_new_candle():

    exchange = ccxt.binance({
        "options": {"defaultType": "future"}
    })

    # Function for saving new candles
    async def save_candle_to_db(timeframe, df_candle):
        conn = await get_connection()
        try:
            table_name = table_names.get(timeframe)

            # Create table if non exist.
            await conn.execute(f"""
                CREATE TABLE IF NOT EXISTS {table_name} (
                    timestamp TIMESTAMP PRIMARY KEY,
                    open REAL,
                    high REAL,
                    low REAL,
                    close REAL,
                    volume REAL
                );
            """)


            # Get last candle
            last_row = await conn.fetchrow(f"SELECT timestamp FROM {table_name} ORDER BY timestamp DESC LIMIT 1")
            last_timestamp = last_row["timestamp"] if last_row else None

            # Check candle
            new_timestamp = df_candle.iloc[0]["timestamp"].to_pydatetime()

            if new_timestamp > last_timestamp:
                await conn.execute(f"""
                    INSERT INTO {table_name} (timestamp, open, high, low, close, volume)
                    VALUES ($1, $2, $3, $4, $5, $6)
                    ON CONFLICT (timestamp) DO NOTHING
                """, new_timestamp, df_candle.iloc[0]["open"], df_candle.iloc[0]["high"], 
                    df_candle.iloc[0]["low"], df_candle.iloc[0]["close"], df_candle.iloc[0]["volume"])

                await calculate_stoch(timeframe)
                print(f"🟢 New candle {timeframe} append.")
    
        except Exception as e:
            print(f"⚠️ Error in append new candle: {e}")
        finally:
            await close_connection(conn)

    
    while True:
        for timeframe in timeframes:
            try:
                ohlcv = exchange.fetch_ohlcv(currency_pair, timeframe)
                last_candle = ohlcv[-1]
                print(f"🔷 Last candle {timeframe}: {last_candle}")  
                df_candle = pd.DataFrame([last_candle], columns=["timestamp", "open", "high", "low", "close", "volume"])
                df_candle["timestamp"] = pd.to_datetime(df_candle["timestamp"], unit="ms")
                await save_candle_to_db(timeframe, df_candle)
                # We need refresh orderblocks after getting new candle.
                await refresh_order_block_after_new_candle(timeframe)

            except Exception as e:
                print(f"⚠️ Error in loop fetching new candle {timeframe}: {e}")
        
    await asyncio.sleep(10)
    

if __name__ == "__main__":
    asyncio.run(append_new_candle()) 
