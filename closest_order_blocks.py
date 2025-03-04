import sqlite3
import pandas as pd
from core.setings import db_filename

conn = sqlite3.connect(db_filename)
cursor = conn.cursor()

query = f"SELECT timestamp, high, low, type, dataframe, currency FROM {'orderblocks_all'}"
df_orderblocks_all = pd.read_sql(query, conn)

def find_closest_orderblocks(df):
    closest_blocks = []
    
    for (timeframe, order_type), group in df.groupby(["dataframe", "type"]):
        if order_type == "sell":
            closest_block = group.loc[group["low"].idxmin()]  
        else:  # buy
            closest_block = group.loc[group["high"].idxmax()]  
        
        closest_blocks.append(closest_block)
    
    return pd.DataFrame(closest_blocks)

df_closest_orderblocks = find_closest_orderblocks(df_orderblocks_all)
df_closest_orderblocks.to_sql("closest_orderblocks", conn, if_exists="replace", index=False)

conn.commit()
conn.close()

print(df_closest_orderblocks)