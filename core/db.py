import asyncpg
from dotenv import load_dotenv
import os
import asyncio
import asyncpg
from config import USER, PASSWORD, HOST, PORT, DATABASE


# Async connection with parameters.
async def get_connection():

    conn = await asyncpg.connect(
        user=USER,
        password=PASSWORD,
        host=HOST,
        port=PORT,
        database=DATABASE
    )
    return conn

async def close_connection(conn):
    await conn.close()


if __name__ == "__main__":
    asyncio.run(get_connection()) 



