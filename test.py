import asyncio
from core.db import get_connection, close_connection
from core.setings import timeframes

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
            print(f"⛔ Error in get last stoch: {e}")
    
    finally:
        await close_connection(conn)

async def main():
    results = await asyncio.gather(*(get_last_stach(timeframe) for timeframe in timeframes))
    for timeframe, signal in zip(timeframes, results):
        print(f"Timeframe {timeframe}: {signal}")

if __name__ == "__main__":
    asyncio.run(main())

