import asyncio

from app.db.database import engine, Base
from app.db.models import Document

async def create_table():
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)

    print("Database tables created succesfully")


async def main():
    try:
        await create_table()
    finally:
        await engine.dispose()

asyncio.run(main())