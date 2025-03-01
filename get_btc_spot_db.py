"""This module takes two months of data from Binance on the spot market."""

import ccxt
import sqlite3
import pandas as pd
from datetime import datetime, timedelta


# Create an instance of Binance API
binance = ccxt.binance()

# Define trading pair
symbol = "BTC/USDT"

# Define timeframes and corresponding table names in the database
timeframes = {
    "1m": "btc_usdt_1m",
    "5m": "btc_usdt_5m",
    "15m": "btc_usdt_15m",
    "30m": "btc_usdt_30m",
    "1h": "btc_usdt_1h",
    "4h": "btc_usdt_4h",
}

# Define the date range (last 2 months)
end_date = datetime.utcnow()
start_date = end_date - timedelta(days=60)

# Convert dates to milliseconds
since = int(start_date.timestamp() * 1000)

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

    all_data = []
    current_since = since

    while True:
        # Fetch 500 candles at a time
        ohlcv = binance.fetch_ohlcv(symbol, timeframe, since=current_since, limit=500)

        if not ohlcv:
            break  # Stop if no more data is returned

        all_data.extend(ohlcv)

        # Move `since` forward to avoid duplicates
        current_since = ohlcv[-1][0] + 1

        print(f"Fetched {len(ohlcv)} rows, total: {len(all_data)}")

    # Convert to DataFrame
    df = pd.DataFrame(all_data, columns=["timestamp", "open", "high", "low", "close", "volume"])
    
    # Convert timestamp to datetime (UTC timezone, without changing time)
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")

    # Insert data into SQLite
    df["timestamp"] = df["timestamp"].astype(str)  # Convert datetime to string

    df.to_sql(table_name, conn, if_exists="replace", index=False)

    print(f"Saved {len(df)} rows to table '{table_name}'.")

# Close the database connection
conn.close()

print(f"All data successfully saved to {db_filename}")

