"""
OBE Attainment Analysis System - Main Application Entry Point.

This module initializes and configures the FastAPI application with all
necessary middleware, routes, and lifecycle handlers.

Features:
    - CORS middleware for cross-origin requests
    - JWT authentication
    - API versioning (v1)
    - Health check endpoints
    - OpenAPI documentation
    - Graceful startup and shutdown

Author: OBE Analysis Team
Version: 1.0.0
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from app.core.config import settings
from app.core.database import init_db, close_db, check_db_connection
from app.api.v1 import api_router


# =============================================================================
# Application Lifespan Management
# =============================================================================


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    """
    Application lifespan context manager.

    Handles startup and shutdown events for the application.
    Initializes database connections and other resources on startup,
    and cleans them up on shutdown.

    Args:
        app: FastAPI application instance

    Yields:
        None: Control to the application
    """
    # Startup
    print("🚀 Starting OBE Attainment Analysis System...")

    # Initialize database
    try:
        await init_db()
        print("✅ Database initialized successfully")
    except Exception as e:
        print(f"⚠️ Database initialization warning: {e}")

    # Yield control to the application
    yield

    # Shutdown
    print("🛑 Shutting down OBE Attainment Analysis System...")

    # Close database connections
    await close_db()
    print("✅ Database connections closed")


# =============================================================================
# FastAPI Application Configuration
# =============================================================================

app = FastAPI(
    title=settings.app_name,
    description="""
    ## OBE Attainment Analysis System API

    A comprehensive API for Outcome-Based Education (OBE) attainment analysis
    in higher education institutions.

    ### Features

    * **Authentication** - JWT-based authentication with role-based access control
    * **Academic Management** - Programs, courses, and curriculum management
    * **Learning Outcomes** - CLO, PLO, and GA definition and mapping
    * **Assessment** - Assessment creation and score management
    * **Attainment Analysis** - OBE attainment calculation and reporting
    * **AI-Powered Insights** - LLM-based analysis and recommendations

    ### Authentication

    Most endpoints require authentication. Obtain a token via `/api/v1/auth/login`
    and include it in the Authorization header: `Bearer <token>`

    ### Rate Limiting

    API requests are rate-limited to ensure fair usage. Contact administrators
    for higher limits if needed.
    """,
    version=settings.app_version,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    openapi_url="/openapi.json" if settings.debug else None,
    lifespan=lifespan,
    contact={
        "name": "OBE Analysis Team",
        "email": "support@obe-analysis.edu"
    },
    license_info={
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT"
    }
)


# =============================================================================
# Middleware Configuration
# =============================================================================

# CORS Middleware - Allow cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.cors_allow_methods,
    allow_headers=settings.cors_allow_headers,
)

# GZip Middleware - Compress responses
app.add_middleware(GZipMiddleware, minimum_size=1000)


# =============================================================================
# Exception Handlers
# =============================================================================


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
) -> JSONResponse:
    """
    Handle validation errors with detailed messages.

    Args:
        request: Incoming request
        exc: Validation exception

    Returns:
        JSONResponse: Error response with details
    """
    errors = []
    for error in exc.errors():
        field = ".".join(str(loc) for loc in error["loc"])
        errors.append({
            "field": field,
            "message": error["msg"],
            "type": error["type"]
        })

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Validation Error",
            "errors": errors
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(
    request: Request,
    exc: Exception
) -> JSONResponse:
    """
    Handle unexpected exceptions.

    In production, this returns a generic error message.
    In debug mode, it includes the actual error.

    Args:
        request: Incoming request
        exc: Exception

    Returns:
        JSONResponse: Error response
    """
    if settings.debug:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "detail": str(exc),
                "type": type(exc).__name__
            }
        )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "An unexpected error occurred. Please try again later."
        }
    )


# =============================================================================
# Root Endpoints
# =============================================================================


@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint returning API information.

    Returns basic information about the API including
    name, version, and documentation URLs.
    """
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "description": "OBE Attainment Analysis System API",
        "docs": "/docs" if settings.debug else "Disabled in production",
        "health": "/health"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint for monitoring.

    Checks the status of all system components including
    database connectivity and cache availability.

    Returns:
        dict: Health status of all components
    """
    # Check database connection
    db_healthy = await check_db_connection()

    # Overall status
    is_healthy = db_healthy

    return {
        "status": "healthy" if is_healthy else "degraded",
        "version": settings.app_version,
        "environment": settings.environment,
        "components": {
            "database": "healthy" if db_healthy else "unhealthy",
            "api": "healthy"
        }
    }


@app.get("/health/ready", tags=["Health"])
async def readiness_check():
    """
    Kubernetes readiness probe endpoint.

    Returns 200 if the application is ready to receive traffic.
    """
    db_healthy = await check_db_connection()

    if not db_healthy:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "not ready", "reason": "Database unavailable"}
        )

    return {"status": "ready"}


@app.get("/health/live", tags=["Health"])
async def liveness_check():
    """
    Kubernetes liveness probe endpoint.

    Returns 200 if the application is running.
    """
    return {"status": "alive"}


# =============================================================================
# API Router Registration
# =============================================================================

# Register API v1 routes
app.include_router(
    api_router,
    prefix=settings.api_v1_prefix
)


# =============================================================================
# Application Entry Point
# =============================================================================

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        workers=1 if settings.debug else settings.workers
    )
