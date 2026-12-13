import asyncio
from app.db.database import test_db_connection, engine
from dotenv import load_dotenv
load_dotenv()

async def main():
    try:
        await test_db_connection()
    finally:
        await engine.dispose()


asyncio.run(main())