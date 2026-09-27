from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from sayvero.constants import DATA_DIR, DATABASE_URL
from sayvero.models import Base

engine = create_async_engine(DATABASE_URL)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def create_tables():
    DATA_DIR.mkdir(exist_ok=True)
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
