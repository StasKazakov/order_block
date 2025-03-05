"""This module takes 500 candles of data from Binance on the futures market."""

import pandas as pd
from core.setings import currency_pair, table_names, binance, db_filename
from core.db import get_cursor, close_connection
import time
from datetime import datetime, timedelta


def get_btc_futures_db():
    conn, cursor = get_cursor(db_filename)
    # Iterate over each timeframe
    for timeframe, table_name in table_names.items():
        print(f"Fetching data for {timeframe}...")

        # Create table if it doesn't exist
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS {table_name} (
                timestamp TEXT PRIMARY KEY,
                open REAL,
                high REAL,
                low REAL,
                close REAL
            )
        """)
        conn.commit()

        try:
            ohlcv = []
            limit_per_request = 500  # Binance API max candles per request
            since = int((datetime.utcnow() - timedelta(days=120)).timestamp() * 1000)  # Timestamp for 2 months ago

            while True:
                batch = binance.fetch_ohlcv(currency_pair, timeframe, since=since, limit=limit_per_request)

                if not batch:
                    break

                ohlcv.extend(batch)
                since = batch[-1][0] + 1  # Move timestamp forward

                time.sleep(0.5)  # Avoid hitting rate limits

                if len(batch) < limit_per_request:
                    break  # Stop if no more data is available

            if ohlcv:
                df = pd.DataFrame(ohlcv, columns=["timestamp", "open", "high", "low", "close", "volume"])
                df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms").astype(str)
                df.to_sql(table_name, conn, if_exists="replace", index=False)

                print(f"Saved {len(df)} rows to table '{table_name}'.")

        except Exception as e:
            print(f"Error fetching data for {timeframe}: {e}")

    
    print(f"All data successfully saved")
    close_connection()

if __name__ == "__main__":
    get_btc_futures_db()


