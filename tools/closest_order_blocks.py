"""This module calculate closest orderblocks. Max count 8, two for each dataframe"""
import pandas as pd
import asyncio
from core.db import get_connection, close_connection
from core.setings import timeframes

async def get_closest_orderblocks():
    print("🔍 get_closest_orderblocks started")
    
    conn = await get_connection()

    try:
        # Read data from the last_orderblocks table
        query = "SELECT timestamp, high, low, type, dataframe, currency, size FROM last_orderblocks"
        rows = await conn.fetch(query)
        df_last_orderblocks = pd.DataFrame(rows, columns=["timestamp", "high", "low", "type", "dataframe", "currency", "size"])

        # Function to find the closest orderblocks based on 'type' and 'dataframe'
        def find_closest_orderblocks(df):
            closest_blocks = []
            
            for (timeframe, order_type), group in df.groupby(["dataframe", "type"]):
                if order_type == "sell":
                    closest_block = group.loc[group["low"].idxmin()]  # For sell, pick the block with the lowest 'low'
                else:  # For buy, pick the block with the highest 'high'
                    closest_block = group.loc[group["high"].idxmax()]
                
                closest_blocks.append(closest_block)
            
            return pd.DataFrame(closest_blocks)

        # Find the closest orderblocks
        df_closest_orderblocks = find_closest_orderblocks(df_last_orderblocks)

        df_closest_orderblocks['dataframe'] = pd.Categorical(df_closest_orderblocks['dataframe'], categories=timeframes, ordered=True)

        df_closest_orderblocks = df_closest_orderblocks.sort_values('dataframe')

        for timeframe in df_closest_orderblocks['dataframe'].unique():
            # Delete old records for this specific timeframe
            await conn.execute("DELETE FROM closest_orderblocks WHERE dataframe = $1", timeframe)

        # Write the result to the closest_orderblocks table, replacing any existing data
        records = [(row['timestamp'], row['high'], row['low'], row['type'], row['dataframe'], row['currency'], row['size']) 
                   for _, row in df_closest_orderblocks.iterrows()]

        # Insert data in closest_orderblocks
        await conn.executemany("""
            INSERT INTO closest_orderblocks (timestamp, high, low, type, dataframe, currency, size)
            VALUES ($1, $2, $3, $4, $5, $6, $7)
        """, records)

    except Exception as e:
            print(f"⚠️ Error in closest orderblocks: {e}")

    await close_connection(conn)


if __name__ == "__main__":
    asyncio.run(get_closest_orderblocks())


