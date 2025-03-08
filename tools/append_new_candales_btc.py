import time
import ccxt
import pandas as pd
from core.setings import timeframes, currency_pair, table_names, db_filename
from core.functions import refresh_order_block_after_new_candle
import sqlite3
from stochastic.stoch import calculate_stoch

def append_new_candle():

    with sqlite3.connect(db_filename, timeout=10, check_same_thread=False) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 10000;")
        conn.execute("PRAGMA journal_mode = WAL;")
        cursor = conn.cursor()
        exchange = ccxt.binance({
            "options": {"defaultType": "future"}
        })

        # Function for saving new candles
        def save_candle_to_db(tf, df_candle):

            table_name = table_names.get(tf)
            if not table_name:
                print(f"Ошибка: таблица для {tf} не найдена.")
                return


            # Create table if non exist.
            cursor.execute(f"""
                CREATE TABLE IF NOT EXISTS {table_name} (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT UNIQUE,
                    open REAL,
                    high REAL,
                    low REAL,
                    close REAL,
                    volume REAL
                );
            """)

            conn.commit()

            # Get last candle
            cursor.execute(f"SELECT timestamp FROM {table_name} ORDER BY timestamp DESC LIMIT 1")
            last_row = cursor.fetchone()
            last_timestamp = last_row[0] if last_row else None

            # Check candle
            new_timestamp = df_candle.iloc[0]["timestamp"].strftime("%Y-%m-%d %H:%M:%S")

            if new_timestamp != last_timestamp:
                cursor.execute(f"""
                    INSERT INTO {table_name} (timestamp, open, high, low, close, volume)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (new_timestamp, df_candle.iloc[0]["open"], df_candle.iloc[0]["high"], 
                    df_candle.iloc[0]["low"], df_candle.iloc[0]["close"], df_candle.iloc[0]["volume"]))

                calculate_stoch(tf)
            

    while True:
        for tf in timeframes:
            try:
                ohlcv = exchange.fetch_ohlcv(currency_pair, tf)
                last_candle = ohlcv[-1]  
                df_candle = pd.DataFrame([last_candle], columns=["timestamp", "open", "high", "low", "close", "volume"])
                df_candle["timestamp"] = pd.to_datetime(df_candle["timestamp"], unit="ms")
                save_candle_to_db(tf, df_candle)
                # We need refresh orderblocks after getting new candle.
                refresh_order_block_after_new_candle(tf)

            except Exception as e:
                print(f"Ошибка при получении данных для {tf}: {e}")
        
        time.sleep(15)

if __name__ == "__main__":
    append_new_candle() 
