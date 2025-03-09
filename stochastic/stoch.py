import pandas as pd
import asyncio
from core.setings import timeframes, currency_pair
from talib import abstract
from core.db import get_connection, close_connection


async def calculate_stoch(timeframe):
    # Get data from candles and create dataframe
    conn = await get_connection()
    try:
        timeframe_table = f"btc_usdt_{timeframe}" 
        query = f"SELECT timestamp, open, high, low, close, volume FROM {timeframe_table}"
        rows = await conn.fetch(query)
        df_candles = pd.DataFrame(rows, columns=["timestamp", "open", "high", "low", "close", "volume"])

        if df_candles.empty:
            print(f"⚠️ No candles for {timeframe}")
            return

        df_stoch=abstract.STOCH(df_candles)
        df_stoch = pd.concat([df_candles[['timestamp']], df_stoch], axis=1)
        df_stoch = df_stoch.drop(columns=['slowd'])
        df_stoch.insert(1, 'currency', currency_pair)
        df_stoch.insert(2, 'timeframe', timeframe)
        df_stoch['slowk'] = df_stoch['slowk'].round(2)
        df_stoch['signal'] = df_stoch['slowk'].apply(lambda x: -1 if x > 80 else (1 if x < 20 else 0))
        
        create_table_query = f"""
        CREATE TABLE IF NOT EXISTS stoch_btc_{timeframe} (
            timestamp TIMESTAMP PRIMARY KEY,
            currency TEXT,
            timeframe TEXT,
            slowk REAL,
            signal REAL
        )
        """
        await conn.execute(create_table_query)

        insert_query = f"""
        INSERT INTO stoch_btc_{timeframe} (timestamp, currency, timeframe, slowk, signal)
        VALUES ($1, $2, $3, $4, $5)
        ON CONFLICT (timestamp) DO UPDATE SET 
            slowk = EXCLUDED.slowk,
            signal = EXCLUDED.signal
        """
        records = df_stoch[['timestamp', 'currency', 'timeframe', 'slowk', 'signal']].values.tolist()
        await conn.executemany(insert_query, records)

        return df_stoch
    
    except Exception as e:
            print(f"⛔ Error fetching data for {timeframe}: {e}")
    
    await close_connection(conn)

if __name__ == "__main__":
    for timeframe in timeframes:
        asyncio.run(calculate_stoch(timeframe))
        