from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from app.config import settings

# Sync engine for migrations/simple tasks if needed
SQLALCHEMY_DATABASE_URL = settings.DATABASE_URL

# Ensure the URL is correct for standard sqlite if it was set to aiosqlite, 
# but for now we will use standard sync for simplicity unless we need high concurrency on DB writes.
# Given the requirements (logging to sqlite), async is better for the logging part.
# Let's switch to Async Engine.

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession

# Fix URL for async
ASYNC_DATABASE_URL = SQLALCHEMY_DATABASE_URL.replace("sqlite://", "sqlite+aiosqlite://")

engine = create_async_engine(
    ASYNC_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, class_=AsyncSession)

Base = declarative_base()

async def get_db():
    async with SessionLocal() as session:
        yield session
