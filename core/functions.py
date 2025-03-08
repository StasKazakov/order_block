import ccxt
from core.setings import db_filename, timeframes
import pandas as pd
from tools.calculate_order_blocks import calculate_order_blocks
from tools.check_order_block_type import check_order_block
from tools.actual_order_blocks import actual_order_blocks
from tools.closest_order_blocks import get_closest_orderblocks
import sqlite3


# Function to get the current BTC price and timestamp at the futures market
def get_current_price():
    exchange = ccxt.binance({
        "options": {"defaultType": "future"} 
    })

    ticker = exchange.fetch_ticker("BTC/USDT")
    current_price = ticker["last"]
    timestamp = ticker["timestamp"]

    return current_price, timestamp

def delete_broken_order_block(signal): 
    with sqlite3.connect(db_filename, timeout=10, check_same_thread=False) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 10000;")
        conn.execute("PRAGMA journal_mode = WAL;")
        cursor = conn.cursor()
        print(signal)
    
        # Load the closest_orderblocks table into a DataFrame
        query = "SELECT * FROM closest_orderblocks"
        df_closest_orderblocks = pd.read_sql(query, conn)
        
        # Find matching rows where both 'dataframe' and 'type' match
        df_broken_order_block = df_closest_orderblocks[
            (df_closest_orderblocks["dataframe"].values == signal["dataframe"].values) & 
            (df_closest_orderblocks["type"].values == signal["type"].values)
        ]
        
        if not df_broken_order_block.empty:
            # Delete matching rows from the database
            delete_query = """
            DELETE FROM closest_orderblocks 
            WHERE dataframe = ? AND type = ?
            """
            conn.execute(delete_query, (signal["dataframe"].iloc[0], signal["type"].iloc[0]))
            conn.commit()
        
        
        return df_broken_order_block


def get_new_order_block_after_broken(df_broken_order_block):
    with sqlite3.connect(db_filename, timeout=10, check_same_thread=False) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 10000;")
        conn.execute("PRAGMA journal_mode = WAL;")
        
    
        # Load all order blocks
        query = "SELECT * FROM orderblocks_all"
        df_all_orderblocks = pd.read_sql(query, conn)
        
        for _, broken_block in df_broken_order_block.iterrows():
            orderblock_type = broken_block["type"]
            timeframe = broken_block["dataframe"]
            
            # Filter matching order blocks by type and timeframe
            matching_blocks = df_all_orderblocks[
                (df_all_orderblocks["type"] == orderblock_type) & 
                (df_all_orderblocks["dataframe"] == timeframe)
            ]
            
            if not matching_blocks.empty:
                if orderblock_type == "buy":
                    # Find the order block with the highest "high"
                    new_order_block = matching_blocks.loc[matching_blocks["high"].idxmax()]
                else:  # "sell"
                    # Find the order block with the lowest "low"
                    new_order_block = matching_blocks.loc[matching_blocks["low"].idxmin()]
                
                # Insert the new closest order block into the table
                insert_query = """
                INSERT INTO closest_orderblocks (timestamp, high, low, type, dataframe, currency) 
                VALUES (?, ?, ?, ?, ?, ?)
                """
                conn.execute(insert_query, (
                    new_order_block["timestamp"], new_order_block["high"], new_order_block["low"], 
                    new_order_block["type"], new_order_block["dataframe"], new_order_block["currency"]
                ))
                conn.commit()
        

def refresh_order_block_after_broken(signal):
    df_broken_order_block = delete_broken_order_block(signal)
    
    if not df_broken_order_block.empty:
        get_new_order_block_after_broken(df_broken_order_block)


def refresh_order_block_after_new_candle(tf):
    calculate_order_blocks(tf)
    check_order_block(tf)
    actual_order_blocks(tf)
    get_closest_orderblocks()

def get_last_stach(timeframe):
    with sqlite3.connect(db_filename, timeout=10, check_same_thread=False) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 10000;")
        conn.execute("PRAGMA journal_mode = WAL;")
        
        timeframe_table = f"stoch_btc_{timeframe}"
        query = f"""
        SELECT timestamp, currency, timeframe, slowk, signal
        FROM {timeframe_table}
        ORDER BY timestamp DESC
        LIMIT 1
    """
        df_stoch_latest = pd.read_sql(query, conn)

        stoch_latest = df_stoch_latest['signal'].iloc[0] if not df_stoch_latest.empty else None
        
        return stoch_latest

if __name__ == "__main__":
    for timeframe in timeframes:
        get_last_stach(timeframe)




