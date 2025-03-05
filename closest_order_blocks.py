import pandas as pd
import sqlite3
from core.setings import db_filename

def get_closest_orderblocks():
    # Connect to the SQLite database
    conn = sqlite3.connect(db_filename)
    
    # Read data from the orderblocks_all table
    query = f"SELECT timestamp, high, low, type, dataframe, currency FROM {'orderblocks_all'}"
    df_orderblocks_all = pd.read_sql(query, conn)

    # Function to find the closest orderblocks based on 'type' and 'dataframe'
    def find_closest_orderblocks(df):
        closest_blocks = []
        
        for (timeframe, order_type), group in df.groupby(["dataframe", "type"]):
            if order_type == "sell":
                closest_block = group.loc[group["low"].idxmin()]  # For sell, pick the block with the lowest 'low'
            else:  # For buy, pick the block with the highest 'high'
                closest_block = group.loc[group["high"].idxmax()]
            
            closest_blocks.append(closest_block)
        
        return pd.DataFrame(closest_blocks)

    # Find the closest orderblocks
    df_closest_orderblocks = find_closest_orderblocks(df_orderblocks_all)

    # Write the result to the closest_orderblocks table, replacing any existing data
    df_closest_orderblocks.to_sql("closest_orderblocks", conn, if_exists="replace", index=False)
    print(df_closest_orderblocks)
    # Commit and close the connection
    conn.commit()
    conn.close()

if __name__ == "__main__":
    get_closest_orderblocks()


