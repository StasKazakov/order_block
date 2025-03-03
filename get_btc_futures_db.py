"""This module takes two months of data from Binance on the futures market."""

import ccxt
import sqlite3
import pandas as pd
from datetime import datetime, timedelta

# Create an instance of Binance API
binance = ccxt.binance({"options": {"defaultType": "future"}})

# Define trading pair
symbol = "BTC/USDT"

# Define timeframes and corresponding table names in the database
timeframes = {
    "5m": "btc_usdt_5m",
    "15m": "btc_usdt_15m",
    "1h": "btc_usdt_1h",
    "4h": "btc_usdt_4h",
}


# Connect to SQLite database (creates file if not exists)
db_filename = "btc_data.db"
conn = sqlite3.connect(db_filename)
cursor = conn.cursor()

# Iterate over each timeframe
for timeframe, table_name in timeframes.items():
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
        ohlcv = binance.fetch_ohlcv(symbol, timeframe, limit=500)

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

# Close the database connection
conn.close()

print(f"All data successfully saved to {db_filename}")


