import asyncio
from core.db import get_connection, close_connection

async def clean_database():
    conn = await get_connection()
    try:
        query = """
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = 'public';  -- Выбираем только таблицы в схеме 'public'
        """
        tables = await conn.fetch(query)

        for table in tables:
            table_name = table['table_name']

            drop_query = f"DROP TABLE IF EXISTS {table_name} CASCADE;"
            await conn.execute(drop_query)
            print(f"⚠️  Table {table_name} deleted.")
        
    except Exception as e:
        print(f"⛔ Error cleaning database: {e}")
    finally:
        await close_connection(conn)
    
if __name__ == "__main__":
    asyncio.run(clean_database())