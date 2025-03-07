import time
import ccxt
import pandas as pd
from core.db import get_cursor, close_connection
from core.setings import timeframes, currency_pair, table_names, db_filename
from core.functions import refresh_order_block_after_new_candle

def append_new_candle():
    exchange = ccxt.binance({
        "options": {"defaultType": "future"}
    })

    # Function for saving new candles
    def save_candle_to_db(tf, df_candle):

        table_name = table_names.get(tf)
        if not table_name:
            print(f"Ошибка: таблица для {tf} не найдена.")
            return

        conn, cursor = get_cursor(db_filename)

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

            conn.commit()
        

        close_connection()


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

                print(f"{tf}:\n{df_candle}\n")

            except Exception as e:
                print(f"Ошибка при получении данных для {tf}: {e}")
        
        time.sleep(5)

if __name__ == "__main__":
    append_new_candle() 
