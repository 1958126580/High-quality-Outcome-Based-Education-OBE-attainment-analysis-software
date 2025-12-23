"""
API Version 1 Router Configuration.

This module aggregates all v1 API routes and creates the main
API router that is mounted in the main application.

Route Groups:
    - /auth: Authentication endpoints
    - /users: User management
    - /academic: Programs, courses, semesters
    - /outcomes: CLO, PLO, GA management
    - /assessments: Assessment and score management
    - /analysis: OBE analysis and reporting
    - /students: Student management

Author: OBE Analysis Team
Version: 1.0.0
"""

from fastapi import APIRouter

from app.api.v1 import (
    auth,
    users,
    academic,
    outcomes,
    assessments,
    analysis,
    students,
)

# Create main API router
api_router = APIRouter()

# Include all route modules
api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["Authentication"]
)

api_router.include_router(
    users.router,
    prefix="/users",
    tags=["Users"]
)

api_router.include_router(
    academic.router,
    prefix="/academic",
    tags=["Academic"]
)

api_router.include_router(
    outcomes.router,
    prefix="/outcomes",
    tags=["Learning Outcomes"]
)

api_router.include_router(
    assessments.router,
    prefix="/assessments",
    tags=["Assessments"]
)

api_router.include_router(
    analysis.router,
    prefix="/analysis",
    tags=["Analysis"]
)

api_router.include_router(
    students.router,
    prefix="/students",
    tags=["Students"]
)
