import sqlite3
import pandas as pd

# Подключение к базе данных
db_filename = "btc_data.db"
conn = sqlite3.connect(db_filename)

# Список таблиц и соответствующих временных интервалов
tables = {
    "check_order_blocks_15m": "15m",
    "check_order_blocks_5m": "5m",
    "check_order_blocks_1h": "1h",
    "check_order_blocks_4h": "4h"
}

# Список для хранения всех записей
all_records = []

# Сбор данных из каждой таблицы
for table, timeframe in tables.items():
    query = f"SELECT timestamp, high, low, type FROM {table}"
    df = pd.read_sql(query, conn)
    
    # Добавление столбца dataframe с временным интервалом
    df['dataframe'] = timeframe
    df['currency'] = 'BTC/USDT'
    
    
    # Добавление данных в список
    all_records.append(df)

# Объединение всех данных в один DataFrame
all_data = pd.concat(all_records, ignore_index=True)

all_data['size'] = all_data.apply(
    lambda row: (row['high'] - row['low']) / row['high'] * 100 if row['type'] == 'buy' else (row['high'] - row['low']) / row['low'] * 100 
    if row['type'] == 'sell' else None, axis=1)

# Создание или замена таблицы orderblocks_all в базе данных
all_data.to_sql('orderblocks_all', conn, if_exists='replace', index=False)

excel_filename = "orderblocks_all.xlsx"
all_data.to_excel(excel_filename, index=False)

# Закрытие соединения с базой данных
conn.commit()
conn.close()