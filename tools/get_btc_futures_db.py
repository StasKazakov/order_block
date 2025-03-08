"""This module takes 500 candles of data from Binance on the futures market."""

import pandas as pd
from core.setings import currency_pair, table_names, binance, db_filename
import time
from datetime import datetime, timedelta, timezone
import sqlite3


def get_btc_futures_db():

    with sqlite3.connect(db_filename, timeout=10, check_same_thread=False) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout = 10000;")
        conn.execute("PRAGMA journal_mode = WAL;")
        cursor = conn.cursor()

    # Iterate over each timeframe
        for timeframe, table_name in table_names.items():
            print(f"⏱️  Fetching data for {timeframe}...")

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
                since = int((datetime.now(timezone.utc) - timedelta(days=150)).timestamp() * 1000)  # Timestamp for 2 months ago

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

                    print(f"✅ Saved {len(df)} rows to table '{table_name}'.")

            except Exception as e:
                print(f"⛔ Error fetching data for {timeframe}: {e}")



if __name__ == "__main__":
    get_btc_futures_db()


