import pandas as pd
from core.setings import timeframes, currency_pair
from datetime import datetime
from core.db import get_connection, close_connection
import asyncio

async def create_indicator(timeframe):
    print(f"📈 Calculating indicator: {timeframe}")
    conn = await get_connection()
    try:

        table_name = f'ACTUAL_STATUS_{timeframe}'
        timestamp = datetime.now().replace(microsecond=0)

        await conn.execute(f"""
            CREATE TABLE IF NOT EXISTS {table_name} (
                timestamp TIMESTAMP PRIMARY KEY,
                currency TEXT,
                timeframe TEXT,
                trade_status REAL,
                stop_loss REAL,
                take_profit REAL
            )
        """)

        

        timeframe_table = f'actual_status_btc_{timeframe}'
        query = f"SELECT * FROM {timeframe_table}"

        rows = await conn.fetch(query)
        df_actual_status = pd.DataFrame(rows, columns=[
            "timeframe", "tm_MAX_bull", "tm_MIN_bull", "tm_MAX_bear", "tm_MIN_bear", 
            "order_bull", "order_bear", "tm_distance", "actual_status", "stoch"
        ])

        if df_actual_status.empty:
            print(f"⚠️ No data found for {timeframe}")
            return
        
        df_indicator = pd.DataFrame({
            'timestamp': [timestamp], 
            'currency': [currency_pair],
            'timeframe': [timeframe]
        })

        trade_status = 0

        if (df_actual_status['actual_status'].iloc[0] == -1 
            and df_actual_status['tm_distance'].iloc[0] > df_actual_status['order_bear'].iloc[0] / 2
            and df_actual_status['stoch'].iloc[0]):
            trade_status = -1

        elif (df_actual_status['actual_status'].iloc[0] == 1 
            and df_actual_status['tm_distance'].iloc[0] > df_actual_status['order_bull'].iloc[0] / 2
            and df_actual_status['stoch']):
            trade_status = 1

        df_indicator['trade_status'] = [trade_status]

        stop_loss = 0

        if trade_status == -1:
            stop_loss = df_actual_status["tm_MAX_bear"].iloc[0]
        elif trade_status == 1: 
            stop_loss = df_actual_status["tm_MIN_bull"].iloc[0]
        
        
        df_indicator['stop_loss'] = [stop_loss]
        
        take_profit = 0

        if trade_status == -1:
            take_profit = df_actual_status["tm_MAX_bull"].iloc[0]
        elif trade_status == 1: 
            take_profit = df_actual_status["tm_MIN_bear"].iloc[0]

        df_indicator['take_profit'] = [take_profit]

        
        records = df_indicator.to_dict(orient="records")
        query_insert = f"""
            INSERT INTO {table_name} (timestamp, currency, timeframe, trade_status, stop_loss, take_profit)
            VALUES ($1, $2, $3, $4, $5, $6)
        """
        await conn.executemany(query_insert, [tuple(d.values()) for d in records])
    
    except Exception as e:
            print(f"⚠️ Error in indicator {timeframe}: {e}")

    await close_connection(conn)
        

if __name__ == '__main__':
    for timeframe in timeframes:
        asyncio.run(create_indicator(timeframe))