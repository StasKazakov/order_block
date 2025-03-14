import pandas as pd
from core.setings import timeframes
from core.functions import get_last_stach
from core.db import get_connection, close_connection
import asyncio

async def get_actual_status(timeframe):
    
    conn = await get_connection()
    try:
        table_name = f'actual_status_btc_{timeframe}'

        # Create table if it doesn't exist
        await conn.execute(f"""
            CREATE TABLE IF NOT EXISTS {table_name} (
                "timeframe" TEXT PRIMARY KEY,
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
        query_signals = "SELECT * FROM last_signals"

        rows_closest_orderblocks = await conn.fetch(query)
        rows_signals = await conn.fetch(query_signals)

        column_names_closest_orderblocks = ["timestamp", "high", "low", "type", "dataframe", "currency", "size"]
        df_closest_order_blocks = pd.DataFrame(rows_closest_orderblocks, columns=column_names_closest_orderblocks)
        
        column_names_signals = ["id", "type", "time_price", "dataframe", "high", "low", "current_price", "signals"]
        df_signals = pd.DataFrame(rows_signals, columns=column_names_signals)


        if df_closest_order_blocks.empty:
            print(f"⚠️ No closest_orderblocks data for {timeframe}")
            return

        if df_signals.empty:
            print(f"⚠️ No signals data for {timeframe}")
            return
        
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

        
        for _, row in df_filtered_signals.iterrows():
            if row['signals'] != 0:
                actual_status = row['signals']
            else:
                actual_status = 0

        print(f"Actual status {timeframe}: {actual_status}")

        stoch = await get_last_stach(timeframe)


        # Creating DataFrame for insertion
        df_actual_status = pd.DataFrame([{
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
        }])

        print(f"Dataframe actual_status: {df_actual_status}")

        # Writing DataFrame to database (inserting or updating)
        for _, row in df_actual_status.iterrows():
            await conn.execute(f"""
                INSERT INTO {table_name} 
                (timeframe, tm_MAX_bull, tm_MIN_bull, tm_MAX_bear, tm_MIN_bear, 
                order_bull, order_bear, tm_distance, actual_status, stoch) 
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10)
                ON CONFLICT (timeframe) DO UPDATE SET 
                    tm_MAX_bull = EXCLUDED.tm_MAX_bull,
                    tm_MIN_bull = EXCLUDED.tm_MIN_bull,
                    tm_MAX_bear = EXCLUDED.tm_MAX_bear,
                    tm_MIN_bear = EXCLUDED.tm_MIN_bear,
                    order_bull = EXCLUDED.order_bull,
                    order_bear = EXCLUDED.order_bear,
                    tm_distance = EXCLUDED.tm_distance,
                    actual_status = EXCLUDED.actual_status,
                    stoch = EXCLUDED.stoch
            """, *row)
        
    except Exception as e:
            print(f"⚠️ Error in get actual status {timeframe}: {e}")

    finally:
        await close_connection(conn)
        

if __name__ == "__main__":
    for timeframe in timeframes:
        asyncio.run(get_actual_status(timeframe))