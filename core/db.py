import asyncpg
import os
import asyncio
from dotenv import load_dotenv

load_dotenv()

USER = os.getenv("USER")
PASSWORD = os.getenv("PASSWORD")
HOST = os.getenv("HOST")
PORT = os.getenv("PORT")
DATABASE = os.getenv("DATABASE")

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



