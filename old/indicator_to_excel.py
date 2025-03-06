import pandas as pd
import os
from core.db import get_cursor, close_connection
from core.setings import db_filename, timeframes

def indicator_to_excel():
    conn, cursor = get_cursor(db_filename)
    df_actual_status = pd.DataFrame()

    for timeframe in timeframes:
        table_name = f'indicator_btc_{timeframe}'
        query = f"SELECT * FROM {table_name}"
        
        df_temp = pd.read_sql(query, conn)
        df_actual_status = pd.concat([df_actual_status, df_temp], ignore_index=True)
    
    excel_filename = "indicator_btc.xlsx"
    df_actual_status.to_excel(excel_filename, index=False)
        
    close_connection()
    
indicator_to_excel()