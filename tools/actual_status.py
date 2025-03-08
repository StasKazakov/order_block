import pandas as pd
from core.setings import db_filename, timeframes
from core.functions import get_last_stach
import sqlite3

def get_actual_status(timeframe):
    
    with sqlite3.connect(db_filename, timeout=10, check_same_thread=False) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 10000;")
        conn.execute("PRAGMA journal_mode = WAL;")
        cursor = conn.cursor()

        table_name = f'actual_status_btc_{timeframe}'

        # Create table if it doesn't exist
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS {table_name} (
                "{timeframe}" TEXT PRIMARY KEY,
                tm_MAX_bull REAL,
                tm_MIN_bull REAL,
                tm_MAX_bear REAL,
                tm_MIN_bear REAL,
                order_bull REAL,
                order_bear REAL,
                tm_distance REAL,
                actual_status REAL,
                stoch REAL
            )
        """)

        df_actual_status = pd.DataFrame(columns=[
            "timeframe", "tm_MAX_bull", "tm_MIN_bull", "tm_MAX_bear", "tm_MIN_bear", 
            "order_bull", "order_bear", "tm_distance", "actual_status"
        ])

        query = "SELECT * FROM closest_orderblocks"
        query_signals = "SELECT * FROM signals"
        df_closest_order_blocks = pd.read_sql(query, conn)
        df_signals = pd.read_sql(query_signals, conn)
        df_filtered = df_closest_order_blocks[df_closest_order_blocks['dataframe'] == timeframe]
        df_buy = df_filtered[df_filtered['type'] == 'buy']
        df_sell = df_filtered[df_filtered['type'] == 'sell']

        data = []

        for _, row in df_buy.iterrows():
            tm_MAX_bull = row['high']
            tm_MIN_bull = row['low']

        for _, row in df_sell.iterrows():
            tm_MAX_bear = row['high']
            tm_MIN_bear = row['low']

        order_bull = round(((tm_MAX_bull - tm_MIN_bull) / tm_MAX_bull) * 100, 2)
        order_bear = round(((tm_MAX_bear - tm_MIN_bear) / tm_MIN_bear) * 100, 2)

        tm_distance = round(((tm_MIN_bear - tm_MAX_bull) / tm_MIN_bear) * 100, 2)

        df_filtered_signals = df_signals[df_signals['dataframe'] == timeframe]

        actual_status = 0
        
        for _, row in df_filtered_signals.iterrows():
            if row['signals'] != 0:
                actual_status = row['signals']
            else:
                actual_status = 0

        stoch = get_last_stach(timeframe)


        data.append({
                "timeframe": timeframe,
                "tm_MAX_bull": tm_MAX_bull,  
                "tm_MIN_bull": tm_MIN_bull,  
                "tm_MAX_bear": tm_MAX_bear,
                "tm_MIN_bear": tm_MIN_bear,
                "order_bull": order_bull,   
                "order_bear": order_bear,   
                "tm_distance": tm_distance,  
                "actual_status": actual_status,
                "stoch": stoch 
            })
        
        df_actual_status = pd.DataFrame(data)

        # Writing data to database.
        df_actual_status.to_sql(table_name, conn, if_exists='replace', index=False)
        
        conn.commit()
        

if __name__ == "__main__":
    for timeframe in timeframes:
        get_actual_status(timeframe)