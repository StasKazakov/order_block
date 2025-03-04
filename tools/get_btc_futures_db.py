"""This module takes 500 candles of data from Binance on the futures market."""

import pandas as pd
from core.setings import currency_pair, table_names, binance
from core.db import conn, cursor

def get_btc_futures_db():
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
            # Load only the last 500 candles
            ohlcv = binance.fetch_ohlcv(currency_pair, timeframe, limit=500)

            if ohlcv:
                # Convert data to DataFrame
                df = pd.DataFrame(ohlcv, columns=["timestamp", "open", "high", "low", "close", "volume"])
                
                # Convert timestamp to datetime (UTC)
                df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")

                # Convert date to string for database storage
                df["timestamp"] = df["timestamp"].astype(str)

                # Save data to SQLite
                df.to_sql(table_name, conn, if_exists="replace", index=False)

                print(f"Saved {len(df)} rows to table '{table_name}'.")
        except Exception as e:
            print(f"Error fetching data for {timeframe}: {e}")

    
    print(f"All data successfully saved")

if __name__ == "__main__":
    get_btc_futures_db()


