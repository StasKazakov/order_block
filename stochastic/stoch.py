import talib
import pandas as pd
from core.setings import db_filename
from core.setings import timeframes, currency_pair
from talib import abstract
import sqlite3


def calculate_stoch(timeframe):
    # Get data from candles and create dataframe
    with sqlite3.connect(db_filename, timeout=10, check_same_thread=False) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 10000;")
        conn.execute("PRAGMA journal_mode = WAL;")
        
        timeframe_table = f"btc_usdt_{timeframe}" 
        query = f"SELECT timestamp, open, high, low, close, volume FROM {timeframe_table}"
        df_candles = pd.read_sql(query, conn)

        df_stoch=abstract.STOCH(df_candles)
        df_stoch = pd.concat([df_candles[['timestamp']], df_stoch], axis=1)
        df_stoch = df_stoch.drop(columns=['slowd'])
        df_stoch.insert(1, 'currency', currency_pair)
        df_stoch.insert(2, 'timeframe', timeframe)
        df_stoch['slowk'] = df_stoch['slowk'].round(2)
        df_stoch['signal'] = df_stoch['slowk'].apply(lambda x: -1 if x > 80 else (1 if x < 20 else 0))
        
        create_table_query = f"""
        CREATE TABLE IF NOT EXISTS stoch_btc_{timeframe} (
            timestamp INTEGER PRIMARY KEY,
            currency TEXT,
            timeframe TEXT,
            slowk REAL,
            signal REAL
        )
        """
        conn.execute(create_table_query)
        df_stoch.to_sql(f"stoch_btc_{timeframe}", conn, if_exists="replace", index=False)

        return df_stoch

if __name__ == "__main__":
    for timeframe in timeframes:
        calculate_stoch(timeframe)
        