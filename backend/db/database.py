"""
Database Connection and Session Management
"""

import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool, StaticPool
from dotenv import load_dotenv

from db.models import Base

load_dotenv()

# Database URL construction
POSTGRES_USER = os.getenv("POSTGRES_USER", "customer_service_user")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "password")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_DB = os.getenv("POSTGRES_DB", "customer_service_db")

# Check if we should use SQLite for development
USE_SQLITE = os.getenv("USE_SQLITE", "true").lower() == "true"

if USE_SQLITE:
    # Use SQLite for development
    DATABASE_URL = "sqlite+aiosqlite:///./customer_service.db"
    engine = create_async_engine(
        DATABASE_URL,
        echo=os.getenv("DEBUG", "False").lower() == "true",
        connect_args={"check_same_thread": False},
        # NullPool creates new connection each time - better for async SQLite
        poolclass=NullPool,
    )
else:
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        f"postgresql+asyncpg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
    )
    # Create async engine for PostgreSQL
    engine = create_async_engine(
        DATABASE_URL,
        echo=os.getenv("DEBUG", "False").lower() == "true",
        poolclass=NullPool,  # Disable connection pooling for better async behavior
    )

# Create session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


async def init_db():
    """Initialize database tables"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def close_db():
    """Close database connections"""
    await engine.dispose()


@asynccontextmanager
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Get database session with context manager"""
    session = AsyncSessionLocal()
    try:
        yield session
        await session.commit()
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for FastAPI routes"""
    async with get_db_session() as session:
        yield session
