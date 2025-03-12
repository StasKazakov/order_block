"""This module takes 500 candles of data from Binance on the futures market."""

import pandas as pd
from core.setings import currency_pair, table_names, binance
from datetime import datetime, timedelta, timezone
import asyncio
from core.db import get_connection, close_connection
from asyncpg.exceptions import PostgresError


async def get_btc_futures_db():

    conn = await get_connection()
    
    # Iterate over each timeframe
    for timeframe, table_name in table_names.items():
        print(f"⏱️  Fetching data for {timeframe}...")
        try:
            # Create table if it doesn't exist
            await conn.execute(f"""
                CREATE TABLE IF NOT EXISTS {table_name} (
                    timestamp TIMESTAMP PRIMARY KEY,
                    open REAL,
                    high REAL,
                    low REAL,
                    close REAL,
                    volume REAL
                )
            """)
            
        except PostgresError as e:
            print(f"Error connecting to the database: {e}")
            raise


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

                await asyncio.sleep(0.5)  # Avoid hitting rate limits

                if len(batch) < limit_per_request:
                    break  # Stop if no more data is available

            if ohlcv:
                df = pd.DataFrame(ohlcv, columns=["timestamp", "open", "high", "low", "close", "volume"])
                df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")

                await conn.copy_records_to_table(
                    table_name,
                    records=df[["timestamp", "open", "high", "low", "close", "volume"]].values.tolist()
                )

                print(f"✅ Saved {len(df)} rows to table '{table_name}'.")

        except Exception as e:
            print(f"⚠️ Error fetching data for {timeframe}: {e}")

    await close_connection(conn)

if __name__ == "__main__":
    asyncio.run(get_btc_futures_db())


