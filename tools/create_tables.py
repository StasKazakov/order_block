import asyncio
from core.db import get_connection, close_connection
from asyncpg.exceptions import PostgresError

async def create_tables():
    conn = await get_connection()

    try:
        # Create table closest_orderblocks
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS closest_orderblocks (
                timestamp TIMESTAMP,
                high REAL,
                low REAL,
                type TEXT,
                dataframe TEXT,
                currency TEXT,
                size REAL
            )
        """)

        # Create table last_orderblocks
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS last_orderblocks (
                timestamp TIMESTAMP,
                high REAL,
                low REAL,
                type TEXT,
                dataframe TEXT,
                currency TEXT,
                size REAL
            )
        """)

        # Create table signals
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS last_signals (
                id SERIAL PRIMARY KEY,
                type TEXT,
                time_price TEXT,
                dataframe TEXT,
                high REAL,
                low REAL,
                current_price REAL,
                signals INTEGER
            );
        """)


    except PostgresError as e:
        print(f"Error connecting to the database: {e}")
        raise

    finally:
        await close_connection(conn)


if __name__ == "__main__":
    asyncio.run(create_tables())