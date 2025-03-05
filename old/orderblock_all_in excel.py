import sqlite3
import pandas as pd


conn = sqlite3.connect("btc_data.db")
query = f"SELECT timestamp, high, low, type, dataframe, currency, size  FROM orderblocks_all"
df = pd.read_sql(query, conn)

excel_filename = "orderblocks_all.xlsx"
df.to_excel(excel_filename, index=False)

