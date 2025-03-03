import sqlite3
import pandas as pd

# Имя базы данных и Excel файла
db_filename = "btc_data.db"
excel_filename = "signals.xlsx"

# Создаем подключение к базе данных
conn = sqlite3.connect(db_filename)

# Читаем данные из таблицы signals в DataFrame
df_signals = pd.read_sql("SELECT * FROM signals", conn)

# Закрываем соединение с базой данных
conn.close()

# Записываем данные в Excel
df_signals.to_excel(excel_filename, index=False)

print(f"Данные успешно экспортированы в {excel_filename}")
