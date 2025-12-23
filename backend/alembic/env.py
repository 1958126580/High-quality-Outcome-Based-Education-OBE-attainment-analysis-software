"""
Alembic Environment Configuration.

This module configures the Alembic migration environment for the
OBE Attainment Analysis System. It handles both online and offline
migration modes and integrates with the SQLAlchemy models.

Author: OBE Analysis Team
Version: 1.0.0
"""

import asyncio
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context

# Import application configuration and models
from app.core.config import settings
from app.core.database import Base

# Import all models to ensure they are registered with Base.metadata
from app.models.user import User
from app.models.academic import (
    Department,
    Program,
    Course,
    Semester,
    CourseOffering,
)
from app.models.outcome import (
    GraduateAttribute,
    ProgramLearningOutcome,
    CourseLearningOutcome,
    CLOPLOMapping,
    PLOGAMapping,
)
from app.models.assessment import (
    Assessment,
    AssessmentComponent,
    Student,
    Enrollment,
    StudentScore,
)
from app.models.analysis import (
    AnalysisTask,
    AnalysisResult,
    AttainmentRecord,
    ImprovementPlan,
)


# =============================================================================
# Alembic Configuration
# =============================================================================

# This is the Alembic Config object, which provides access to values
# from the .ini file
config = context.config

# Override sqlalchemy.url with our settings
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL)

# Interpret the config file for Python logging
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Set target metadata for autogenerate support
target_metadata = Base.metadata


# =============================================================================
# Migration Functions
# =============================================================================

def run_migrations_offline() -> None:
    """
    Run migrations in 'offline' mode.

    This configures the context with just a URL and not an Engine.
    By skipping Engine creation, we don't need a DBAPI available.

    Calls to context.execute() emit the given string to the script output.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        compare_server_default=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    """
    Execute migrations within a connection context.

    Args:
        connection: SQLAlchemy database connection
    """
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
        compare_server_default=True,
    )

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """
    Run migrations in async mode.

    Creates an async Engine and executes migrations within
    an async connection context.
    """
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    """
    Run migrations in 'online' mode.

    Creates an async Engine and associates a connection with the context.
    """
    asyncio.run(run_async_migrations())


# =============================================================================
# Migration Execution
# =============================================================================

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
