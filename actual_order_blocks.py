import sqlite3
import pandas as pd
from core.setings import db_filename, timeframes


def actual_order_blocks(timeframe):
    conn = sqlite3.connect(db_filename)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS orderblocks_all (
            timestamp INTEGER,
            high REAL,
            low REAL,
            type TEXT,
            dataframe TEXT,
            currency TEXT,
            size REAL
        )
    """)
    conn.execute("DELETE FROM orderblocks_all WHERE dataframe = ?", (timeframe,))
    all_records = []
    timeframe_table = f"check_order_blocks_{timeframe}"
    query = f"SELECT timestamp, high, low, type FROM {timeframe_table}"
    df = pd.read_sql(query, conn)
    
    df['dataframe'] = timeframe
    df['currency'] = 'BTC/USDT'
    
    all_records.append(df)

    all_data = pd.concat(all_records, ignore_index=True)

    all_data['size'] = all_data.apply(
    lambda row: (row['high'] - row['low']) / row['high'] * 100 if row['type'] == 'buy' else (row['high'] - row['low']) / row['low'] * 100 
    if row['type'] == 'sell' else None, axis=1)

    
    all_data.to_sql('orderblocks_all', conn, if_exists='append', index=False)

    excel_filename = "orderblocks_all.xlsx"
    all_data.to_excel(excel_filename, index=False)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    for timeframe in timeframes:
        actual_order_blocks(timeframe)