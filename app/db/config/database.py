
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text
from app.config.settings import DATABASE_URL
from app.utils.logger import logger
from fastapi import Depends

# Ensure DATABASE_URL is in async format, e.g. 'postgresql+asyncpg://...'
engine = create_async_engine(DATABASE_URL, echo=True)
AsyncSessionLocal = sessionmaker(
	bind=engine,
	class_=AsyncSession,
	expire_on_commit=False
)

async def get_db():
	async with AsyncSessionLocal() as session:
		yield session

async def test_connection():
	try:
		async with engine.connect() as conn:
			await conn.execute(text("SELECT 1"))
		logger.info("Async DB connected successfully")
	except Exception as e:
		logger.error(f"Async DB connection failed: {e}")
