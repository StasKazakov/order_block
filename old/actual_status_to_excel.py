import pandas as pd
import os
from core.db import get_cursor, close_connection
from core.setings import db_filename, timeframes

def get_actual_status_to_excel():
    conn, cursor = get_cursor(db_filename)
    df_actual_status = pd.DataFrame()

    for timeframe in timeframes:
        table_name = f'actual_status_btc_{timeframe}'
        query = f"SELECT * FROM {table_name}"
        
        df_temp = pd.read_sql(query, conn)
        df_actual_status = pd.concat([df_actual_status, df_temp], ignore_index=True)
    
    excel_filename = "actual_status_btc.xlsx"
    df_actual_status.to_excel(excel_filename, index=False)
        
    close_connection()
    
get_actual_status_to_excel()



