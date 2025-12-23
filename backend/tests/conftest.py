"""
Pytest Configuration and Fixtures.

This module provides shared fixtures and configuration for all tests
in the OBE Attainment Analysis System test suite.

Author: OBE Analysis Team
Version: 1.0.0
"""

import asyncio
from typing import AsyncGenerator, Generator
from datetime import datetime, date

import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

from app.main import app
from app.core.database import Base, get_db
from app.core.config import settings


# =============================================================================
# Test Database Configuration
# =============================================================================

# Use SQLite for testing to avoid external dependencies
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    poolclass=NullPool,
    echo=False,
)

TestSessionLocal = async_sessionmaker(
    bind=test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


# =============================================================================
# Event Loop Configuration
# =============================================================================

@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """
    Create an event loop for the test session.

    This fixture provides a single event loop for all async tests
    in the session, improving test performance.
    """
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


# =============================================================================
# Database Fixtures
# =============================================================================

@pytest_asyncio.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Provide a clean database session for each test.

    This fixture:
    1. Creates all tables before the test
    2. Provides a session for database operations
    3. Rolls back all changes after the test
    4. Drops all tables to ensure clean state
    """
    # Create tables
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Provide session
    async with TestSessionLocal() as session:
        yield session
        await session.rollback()

    # Drop tables after test
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(scope="function")
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """
    Provide an async HTTP client for API testing.

    This fixture overrides the database dependency to use the test
    database session, ensuring tests are isolated from production data.
    """
    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


# =============================================================================
# Sample Data Fixtures
# =============================================================================

@pytest.fixture
def sample_student_scores() -> list[dict]:
    """
    Provide sample student score data for testing.

    Returns:
        List of dictionaries containing student IDs and their scores
    """
    return [
        {"student_id": 1, "score": 85.5, "max_score": 100},
        {"student_id": 2, "score": 72.0, "max_score": 100},
        {"student_id": 3, "score": 91.0, "max_score": 100},
        {"student_id": 4, "score": 68.5, "max_score": 100},
        {"student_id": 5, "score": 78.0, "max_score": 100},
        {"student_id": 6, "score": 88.5, "max_score": 100},
        {"student_id": 7, "score": 65.0, "max_score": 100},
        {"student_id": 8, "score": 82.0, "max_score": 100},
        {"student_id": 9, "score": 75.5, "max_score": 100},
        {"student_id": 10, "score": 95.0, "max_score": 100},
    ]


@pytest.fixture
def sample_clo_data() -> dict:
    """
    Provide sample CLO data for testing.

    Returns:
        Dictionary containing CLO configuration
    """
    return {
        "id": 1,
        "code": "CLO1",
        "name": "Understanding Programming Fundamentals",
        "bloom_level": "understand",
        "attainment_target": 0.70,
        "weight": 1.0,
    }


@pytest.fixture
def sample_plo_data() -> dict:
    """
    Provide sample PLO data for testing.

    Returns:
        Dictionary containing PLO configuration
    """
    return {
        "id": 1,
        "code": "PLO1",
        "name": "Computing Fundamentals",
        "bloom_level": "apply",
        "attainment_target": 0.70,
        "weight": 1.0,
    }


@pytest.fixture
def sample_assessment_data() -> list[dict]:
    """
    Provide sample assessment data for testing.

    Returns:
        List of assessment configurations
    """
    return [
        {
            "id": 1,
            "name": "Midterm Exam",
            "type": "exam",
            "max_score": 100,
            "weight": 0.30,
            "clo_mappings": [1, 2],
        },
        {
            "id": 2,
            "name": "Final Exam",
            "type": "exam",
            "max_score": 100,
            "weight": 0.40,
            "clo_mappings": [1, 2, 3],
        },
        {
            "id": 3,
            "name": "Programming Assignment",
            "type": "assignment",
            "max_score": 50,
            "weight": 0.15,
            "clo_mappings": [3],
        },
        {
            "id": 4,
            "name": "Lab Reports",
            "type": "lab",
            "max_score": 100,
            "weight": 0.15,
            "clo_mappings": [2, 3],
        },
    ]


@pytest.fixture
def sample_clo_plo_mapping() -> list[dict]:
    """
    Provide sample CLO-PLO mapping data.

    Returns:
        List of mapping relationships
    """
    return [
        {"clo_id": 1, "plo_id": 1, "contribution_level": 3, "weight": 1.0},
        {"clo_id": 2, "plo_id": 1, "contribution_level": 2, "weight": 1.0},
        {"clo_id": 2, "plo_id": 2, "contribution_level": 3, "weight": 1.0},
        {"clo_id": 3, "plo_id": 2, "contribution_level": 2, "weight": 1.0},
        {"clo_id": 3, "plo_id": 3, "contribution_level": 3, "weight": 1.0},
    ]


@pytest.fixture
def sample_user_data() -> dict:
    """
    Provide sample user registration data.

    Returns:
        Dictionary with user registration fields
    """
    return {
        "email": "testuser@university.edu",
        "username": "testuser",
        "password": "SecurePass123!",
        "full_name": "Test User",
        "role": "instructor",
    }


@pytest.fixture
def sample_program_data() -> dict:
    """
    Provide sample program data.

    Returns:
        Dictionary with program configuration
    """
    return {
        "code": "BSCS",
        "name": "Bachelor of Science in Computer Science",
        "description": "Comprehensive computer science program",
        "department_id": 1,
        "degree_level": "Bachelor",
        "total_credits": 130,
        "duration_years": 4,
    }


@pytest.fixture
def sample_course_data() -> dict:
    """
    Provide sample course data.

    Returns:
        Dictionary with course configuration
    """
    return {
        "code": "CS101",
        "name": "Introduction to Programming",
        "description": "Fundamentals of programming using Python",
        "program_id": 1,
        "credits": 3,
        "lecture_hours": 2,
        "lab_hours": 2,
        "semester_offered": 1,
    }


@pytest.fixture
def sample_semester_data() -> dict:
    """
    Provide sample semester data.

    Returns:
        Dictionary with semester configuration
    """
    return {
        "name": "Fall 2024",
        "code": "F2024",
        "academic_year": "2024-2025",
        "start_date": date(2024, 9, 1),
        "end_date": date(2024, 12, 20),
        "is_current": True,
    }


# =============================================================================
# Helper Functions
# =============================================================================

def calculate_expected_attainment(scores: list[dict], threshold: float = 0.6) -> float:
    """
    Calculate expected attainment using the threshold method.

    Args:
        scores: List of score dictionaries with 'score' and 'max_score' keys
        threshold: Minimum percentage to be considered achieving the outcome

    Returns:
        Attainment percentage as a decimal (0-1)
    """
    if not scores:
        return 0.0

    achieving_count = 0
    for score_data in scores:
        percentage = score_data["score"] / score_data["max_score"]
        if percentage >= threshold:
            achieving_count += 1

    return achieving_count / len(scores)


def calculate_expected_weighted_attainment(
    scores: list[dict],
    weights: list[float] | None = None
) -> float:
    """
    Calculate expected weighted average attainment.

    Args:
        scores: List of score dictionaries
        weights: Optional list of weights (defaults to equal weights)

    Returns:
        Weighted average attainment as a decimal (0-1)
    """
    if not scores:
        return 0.0

    if weights is None:
        weights = [1.0] * len(scores)

    total_weighted = 0.0
    total_weight = 0.0

    for score_data, weight in zip(scores, weights):
        percentage = score_data["score"] / score_data["max_score"]
        total_weighted += percentage * weight
        total_weight += weight

    return total_weighted / total_weight if total_weight > 0 else 0.0
