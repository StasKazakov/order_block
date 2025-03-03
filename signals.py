import sqlite3
import pandas as pd
from core.functions import get_current_price

db_filename = "btc_data.db"

conn = sqlite3.connect(db_filename)
cursor = conn.cursor()

# Создаем таблицу signals, если она еще не существует
cursor.execute("""
    CREATE TABLE IF NOT EXISTS signals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        type TEXT,
        time_price TEXT,
        dataframe TEXT,
        high REAL,
        low REAL,
        current_price REAL,
        signals INTEGER
    );
""")
conn.commit()

conn.close()

while True:
    conn = sqlite3.connect(db_filename)

    query = "SELECT * FROM orderblocks_all"
    df_signals = pd.read_sql(query, conn)

    conn.close()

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


    print(df_signals)

    conn = sqlite3.connect(db_filename)
    cursor = conn.cursor()

    # Предположим, что структура таблицы signals уже существует и соответствует структуре df_signals
    for _, row in df_signals.iterrows():
        cursor.execute("""
            INSERT INTO signals (type, time_price, dataframe, high, low, current_price,  signals)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (row["type"], row["time_price"], row["dataframe"], row["high"], row["low"], row["current_price"], row["signals"]))

    conn.commit()
    conn.close()
    

   