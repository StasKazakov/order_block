import asyncpg
from dotenv import load_dotenv
import os
import asyncio
from config import USER, PASSWORD, HOST, PORT, DATABASE

# os.environ.clear()
# load_dotenv()


# user = os.getenv("USER")
# password = os.getenv("PASSWORD")
# host = os.getenv("HOST")
# port = os.getenv("PORT")
# database = os.getenv("DATABASE")

# if not all([user, password, host, port, database]):
#     raise ValueError("⛔ One or more environment variables are missing!")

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



