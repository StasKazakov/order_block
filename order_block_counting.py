""""This module calculates orderblocks based on data from the database."""
import sqlite3
import pandas as pd
from core.setings import timeframes

# Get data from database.
def calculate_order_block(timeframe):
    db_filename = "btc_data.db"
    conn = sqlite3.connect(db_filename)
    timeframe_table = f"btc_usdt_{timeframe}" 
    query = f"SELECT timestamp, open, high, low, close, volume FROM {timeframe_table}"
    df = pd.read_sql(query, conn)
    conn.close()

    df.insert(0, 'number', range(1, len(df) + 1))

    # Calculate the candle length
    df["candle_length"] = df["high"] - df["low"]

    # Find the longest candle in each rolling window of 5 candles
    df["max_candle"] = df["candle_length"].rolling(window=9, center=True, min_periods=1).max()

    # Keep only the rows where the candle length is the longest in the window
    df_longest_candles = df[df["candle_length"] == df["max_candle"]].drop(columns=["candle_length", "max_candle"])

    # Find the highest volume in each rolling window of 5 candles
    df["max_volume"] = df["volume"].rolling(window=9, center=True, min_periods=1).max()

    # Keep only the rows where the volume is the highest in the window
    df_max_volume = df[df["volume"] == df["max_volume"]].drop(columns=["max_volume"])
    order_block = df_longest_candles.merge(df_max_volume, on=["number", "timestamp", "open", "high", "low", "close", "volume"])

    # Создаем список индексов, которые нужно удалить
    indexes_to_remove = []

    # Проходим по всем строкам в order_block
    for i in range(1, len(order_block)):
        # Проверяем разницу по номерам между текущей и предыдущей свечой
        if abs(order_block.iloc[i]['number'] - order_block.iloc[i-1]['number']) < 5:
            # Сравниваем объемы двух свечей
            if order_block.iloc[i]['volume'] < order_block.iloc[i-1]['volume']:
                # Если объем текущей свечи меньше, добавляем ее индекс в список на удаление
                indexes_to_remove.append(i)
            else:
                # Если объем предыдущей свечи меньше, добавляем ее индекс в список на удаление
                indexes_to_remove.append(i-1)

    # Удаляем строки с индексами, которые нужно удалить
    order_block = order_block.drop(indexes_to_remove)

    # Connect to the database
    conn = sqlite3.connect(db_filename)
    create_table_query = f"""
    CREATE TABLE IF NOT EXISTS order_block_btc_{timeframe} (
        timestamp INTEGER PRIMARY KEY,
        open REAL,
        high REAL,
        low REAL,
        close REAL,
        volume REAL
    )
    """
    conn.execute(create_table_query)
    order_block.to_sql(f"order_block_btc_{timeframe}", conn, if_exists="replace", index=False)
    conn.close()

    excel_filename = f"order_block_btc_{timeframe}.xlsx"

    # Write the order_block dataframe to an Excel file
    # with pd.ExcelWriter(excel_filename, engine="openpyxl") as writer:
    #     order_block.to_excel(writer, sheet_name=f"btc_{timeframe}", index=False)

for timeframe in timeframes:
    calculate_order_block(timeframe)