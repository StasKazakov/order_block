import ccxt
from core.setings import timeframes
import pandas as pd
from tools.calculate_order_blocks import calculate_order_blocks
from tools.check_order_block_type import check_order_block
from tools.actual_order_blocks import actual_order_blocks
from tools.closest_order_blocks import get_closest_orderblocks
import ccxt.async_support as ccxt_async 
import asyncio
from core.db import get_connection, close_connection


# Function to get the current BTC price and timestamp at the futures market
async def get_current_price():
    
    exchange = ccxt_async.binance({"options": {"defaultType": "future"}})  
    try:
        ticker = await exchange.fetch_ticker("BTC/USDT")
        print(f"💵 Current BTC price: {ticker["last"]}")  
        return ticker["last"], ticker["timestamp"]
    except Exception as e:
        print(f"⚠️  Error fetching price: {e}")
        return None, None
    finally:
        await exchange.close()
    


async def delete_broken_order_block(signal):
    print('❌ Deleting order block') 
    conn = await get_connection()
    try:
        # Load the last orderblocks table into a DataFrame
        query = "SELECT * FROM last_orderblocks"
        rows = await conn.fetch(query)  
        
        df_last_orderblocks = pd.DataFrame(rows, columns=["timestamp", "high", "low", "type", "dataframe", "currency", "size"])
        
        # Find matching rows where both 'dataframe' and 'type' match
        df_broken_order_block = df_last_orderblocks[
            (df_last_orderblocks["dataframe"] == signal["dataframe"].iloc[0]) & 
            (df_last_orderblocks["type"] == signal["type"].iloc[0])
        ]
        
        if not df_broken_order_block.empty:
            # Delete matching rows from the database
            delete_query = """
            DELETE FROM last_orderblocks 
            WHERE dataframe = $1 AND type = $2
            """
            await conn.execute(
                 delete_query, 
                 signal["dataframe"].iloc[0], 
                 signal["type"].iloc[0]
                )
            
        return df_broken_order_block
    
    except Exception as e:
            print(f"⚠️ Error in delite broken orderblock: {e}")

    await close_connection(conn)


async def get_new_order_block_after_broken(df_broken_order_block):
    conn = await get_connection()
    print("🔍 Get new order block after broken")
        
    try:
        # Load all order blocks
        query = "SELECT * FROM last_orderblocks"
        rows = await conn.fetch(query)  
        df_all_orderblocks = pd.DataFrame(rows, columns=["timestamp", "high", "low", "type", "dataframe", "currency", "size"])
        
        for _, broken_block in df_broken_order_block.iterrows():
            orderblock_type = broken_block["type"]
            timeframe = broken_block["dataframe"]
            
            # Filter matching order blocks by type and timeframe
            matching_blocks = df_all_orderblocks[
                (df_all_orderblocks["type"] == orderblock_type) & 
                (df_all_orderblocks["dataframe"] == timeframe)
            ]
            
            if not matching_blocks.empty:
                if orderblock_type == "buy":
                    # Find the order block with the highest "high"
                    new_order_block = matching_blocks.loc[matching_blocks["high"].idxmax()]
                else:  # "sell"
                    # Find the order block with the lowest "low"
                    new_order_block = matching_blocks.loc[matching_blocks["low"].idxmin()]
                
                # Insert the new closest order block into the table
                insert_query = """
                INSERT INTO closest_orderblocks (timestamp, high, low, type, dataframe, currency) 
                VALUES ($1, $2, $3, $4, $5, $6)
                """
                await conn.execute(insert_query, 
                    new_order_block["timestamp"], new_order_block["high"], new_order_block["low"], 
                    new_order_block["type"], new_order_block["dataframe"], new_order_block["currency"]
                )
                
    except Exception as e:
            print(f"⚠️ Error in get new orderblock after broken: {e}")

    await close_connection(conn)
        

async def refresh_order_block_after_broken(signal):
    print("〽️ Refreshing order block after broken")
    try:
        df_broken_order_block = await delete_broken_order_block(signal)
        
        if not df_broken_order_block.empty:
            await get_new_order_block_after_broken(df_broken_order_block)
    except Exception as e:
            print(f"⚠️ Error in refresh orderblock after broken: {e}")


async def refresh_order_block_after_new_candle(timeframe):
    try:
        await calculate_order_blocks(timeframe)
        await check_order_block(timeframe)
        await actual_order_blocks(timeframe)
        await get_closest_orderblocks()
        
    except Exception as e:
            print(f"⚠️ Error in refresh order block after new candle: {e}")

async def get_last_stach(timeframe):
    conn = await get_connection()
    try:
        timeframe_table = f"stoch_btc_{timeframe}"
        query = f"""
        SELECT timestamp, currency, timeframe, slowk, signal
        FROM {timeframe_table}
        ORDER BY timestamp DESC
        LIMIT 1
    """
        row = await conn.fetchrow(query)

        stoch_latest = row["signal"] if row else None

        return stoch_latest
    
    except Exception as e:
            print(f"⚠️ Error in get last stoch: {e}")
    
    finally:
        await close_connection(conn)


if __name__ == "__main__":
    for timeframe in timeframes:
        asyncio.run(get_last_stach(timeframe))




