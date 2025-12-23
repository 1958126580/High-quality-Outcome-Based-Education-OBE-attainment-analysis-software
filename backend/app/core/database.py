"""
Database Configuration and Session Management Module.

This module provides the core database infrastructure for the OBE Attainment
Analysis System, including:
    - Async SQLAlchemy engine configuration
    - Session factory with proper lifecycle management
    - Base model class for all database entities
    - Dependency injection for FastAPI routes

The module uses SQLAlchemy 2.0+ async features for optimal performance
with PostgreSQL via the asyncpg driver.

Author: OBE Analysis Team
Version: 1.0.0
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy import MetaData
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

# =============================================================================
# Naming Convention for Database Constraints
# =============================================================================
# This convention ensures consistent and predictable constraint names across
# all database migrations, following SQLAlchemy best practices.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",           # Index
    "uq": "uq_%(table_name)s_%(column_0_name)s",  # Unique constraint
    "ck": "ck_%(table_name)s_%(constraint_name)s",  # Check constraint
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",  # Foreign key
    "pk": "pk_%(table_name)s",               # Primary key
}

# =============================================================================
# SQLAlchemy Base Class
# =============================================================================


class Base(DeclarativeBase):
    """
    Base class for all SQLAlchemy ORM models.

    This class provides:
        - Common metadata with naming conventions
        - Automatic table name generation
        - Common methods for model representation

    All database models should inherit from this class to ensure
    consistent behavior and naming conventions.

    Example:
        >>> class User(Base):
        ...     __tablename__ = "users"
        ...     id: Mapped[int] = mapped_column(primary_key=True)
        ...     name: Mapped[str] = mapped_column(String(100))
    """

    metadata = MetaData(naming_convention=NAMING_CONVENTION)

    def __repr__(self) -> str:
        """
        Generate a string representation of the model instance.

        Returns:
            str: String representation with class name and primary key
        """
        # Get primary key columns
        pk_cols = [col.name for col in self.__table__.primary_key.columns]
        pk_values = {col: getattr(self, col, None) for col in pk_cols}
        pk_str = ", ".join(f"{k}={v}" for k, v in pk_values.items())
        return f"<{self.__class__.__name__}({pk_str})>"


# =============================================================================
# Async Engine Configuration
# =============================================================================

# Create async engine with connection pooling
engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,  # Log SQL statements in debug mode
    pool_size=settings.database_pool_size,
    max_overflow=settings.database_max_overflow,
    pool_pre_ping=True,  # Verify connections before use
    pool_recycle=3600,   # Recycle connections after 1 hour
)

# =============================================================================
# Session Factory
# =============================================================================

# Create async session factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,  # Prevent expired attribute access issues
    autocommit=False,
    autoflush=False,
)


# =============================================================================
# Dependency Injection
# =============================================================================


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency injection function for database sessions.

    This async generator creates a new database session for each request
    and ensures proper cleanup after the request is complete.

    Yields:
        AsyncSession: SQLAlchemy async session for database operations

    Usage in FastAPI:
        >>> @router.get("/users")
        ... async def get_users(db: AsyncSession = Depends(get_db)):
        ...     result = await db.execute(select(User))
        ...     return result.scalars().all()

    Note:
        The session is automatically closed when the request completes,
        even if an exception occurs.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


@asynccontextmanager
async def get_db_context() -> AsyncGenerator[AsyncSession, None]:
    """
    Context manager for database sessions outside of FastAPI routes.

    This is useful for background tasks, scripts, and testing where
    the FastAPI dependency injection system is not available.

    Yields:
        AsyncSession: SQLAlchemy async session for database operations

    Usage:
        >>> async with get_db_context() as db:
        ...     result = await db.execute(select(User))
        ...     users = result.scalars().all()
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# =============================================================================
# Database Lifecycle Management
# =============================================================================


async def init_db() -> None:
    """
    Initialize the database by creating all tables.

    This function should be called during application startup to ensure
    all database tables exist. In production, use Alembic migrations
    instead of this function.

    Note:
        This creates tables only if they don't exist. It does not
        update existing table schemas.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def close_db() -> None:
    """
    Close all database connections.

    This function should be called during application shutdown to
    properly close the connection pool and release resources.
    """
    await engine.dispose()


# =============================================================================
# Health Check
# =============================================================================


async def check_db_connection() -> bool:
    """
    Check if the database connection is healthy.

    Returns:
        bool: True if connection is healthy, False otherwise

    Usage:
        >>> is_healthy = await check_db_connection()
        >>> if not is_healthy:
        ...     raise HTTPException(503, "Database unavailable")
    """
    try:
        async with AsyncSessionLocal() as session:
            await session.execute("SELECT 1")
        return True
    except Exception:
        return False
