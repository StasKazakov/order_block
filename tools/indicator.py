import pandas as pd
from core.setings import db_filename, timeframes, currency_pair
from datetime import datetime
import sqlite3


def create_indicator(timeframe):

    with sqlite3.connect(db_filename, timeout=10, check_same_thread=False) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 10000;")
        conn.execute("PRAGMA journal_mode = WAL;")
        cursor = conn.cursor()
        table_name = f'indicator_btc_{timeframe}'
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS {table_name} (
                "{timestamp}" TEXT PRIMARY KEY,
                currency TEXT,
                timeframe TEXT,
                trade_status REAL,
                stop_loss REAL,
                take_profit REAL
            )
        """)


        timeframe_table = f'actual_status_btc_{timeframe}'
        query = f"SELECT * FROM {timeframe_table}"
        df_actual_status= pd.read_sql(query, conn)
        df_indicator = pd.DataFrame({
            'timestamp': [timestamp], 
            'currency': [currency_pair],
            'timeframe': [timeframe]
        })

        trade_status = 0

        if (df_actual_status['actual_status'].iloc[0] == -1 
            and df_actual_status['tm_distance'].iloc[0] > df_actual_status['order_bear'].iloc[0] / 3
            and df_actual_status['stoch'].iloc[0]):
            trade_ststus = -1
        elif (df_actual_status['actual_status'].iloc[0] == 1 
            and df_actual_status['tm_distance'].iloc[0] > df_actual_status['order_bull'].iloc[0] / 3
            and df_actual_status['stoch']):
            trade_ststus = 1

        df_indicator['trade_status'] = [trade_status]

        stop_loss = 0

        if trade_status == -1:
            stop_loss = df_actual_status["tm_MAX_bear"]
        elif trade_status == 1: 
            stop_loss = df_actual_status["tm_MIN_bull"]
        
        
        df_indicator['stop_loss'] = [stop_loss]
        
        take_profit = 0

        if trade_status == -1:
            take_profit = df_actual_status["tm_MAX_bull"]
        elif trade_status == 1: 
            take_profit = df_actual_status["tm_MIN_bear"]

        df_indicator['take_profit'] = [take_profit]

        if trade_status != 0:
            df_indicator.to_sql(table_name, conn, if_exists='append', index=False)
        


if __name__ == '__main__':
    for timeframe in timeframes:
        create_indicator(timeframe)