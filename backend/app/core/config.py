"""
Core Configuration Module for OBE Attainment Analysis System.

This module defines all configuration settings for the application using Pydantic
Settings management. It supports environment variables and .env files for flexible
deployment across different environments (development, staging, production).

Configuration Categories:
    - Application Settings: Basic app configuration
    - Database Settings: PostgreSQL connection parameters
    - Redis Settings: Cache and session management
    - Security Settings: JWT, CORS, and encryption
    - LLM Settings: AI model integration parameters
    - OBE Settings: Educational assessment thresholds

Author: OBE Analysis Team
Version: 1.0.0
"""

from functools import lru_cache
from typing import List, Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    This class uses Pydantic's BaseSettings to automatically load configuration
    from environment variables or .env files. All sensitive values should be
    provided via environment variables in production.

    Attributes:
        app_name: Display name of the application
        app_version: Current version string
        debug: Enable debug mode (disable in production)
        environment: Deployment environment identifier

    Example:
        >>> settings = get_settings()
        >>> print(settings.database_url)
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # ==========================================================================
    # Application Settings
    # ==========================================================================
    app_name: str = Field(
        default="OBE Attainment Analysis System",
        description="Display name of the application"
    )
    app_version: str = Field(
        default="1.0.0",
        description="Current application version"
    )
    debug: bool = Field(
        default=False,
        description="Enable debug mode (disable in production)"
    )
    environment: str = Field(
        default="development",
        description="Deployment environment: development, staging, production"
    )
    api_v1_prefix: str = Field(
        default="/api/v1",
        description="API version 1 URL prefix"
    )

    # ==========================================================================
    # Server Settings
    # ==========================================================================
    host: str = Field(
        default="0.0.0.0",
        description="Server host address"
    )
    port: int = Field(
        default=8000,
        description="Server port number"
    )
    workers: int = Field(
        default=4,
        description="Number of worker processes"
    )

    # ==========================================================================
    # Database Settings (PostgreSQL)
    # ==========================================================================
    database_host: str = Field(
        default="localhost",
        description="PostgreSQL server hostname"
    )
    database_port: int = Field(
        default=5432,
        description="PostgreSQL server port"
    )
    database_user: str = Field(
        default="obe_user",
        description="Database username"
    )
    database_password: str = Field(
        default="obe_password",
        description="Database password (use env var in production)"
    )
    database_name: str = Field(
        default="obe_analysis",
        description="Database name"
    )
    database_pool_size: int = Field(
        default=10,
        description="Connection pool size"
    )
    database_max_overflow: int = Field(
        default=20,
        description="Maximum overflow connections"
    )

    @property
    def database_url(self) -> str:
        """
        Construct the async database URL for SQLAlchemy.

        Returns:
            str: PostgreSQL connection URL with asyncpg driver
        """
        return (
            f"postgresql+asyncpg://{self.database_user}:{self.database_password}"
            f"@{self.database_host}:{self.database_port}/{self.database_name}"
        )

    @property
    def database_url_sync(self) -> str:
        """
        Construct the sync database URL for Alembic migrations.

        Returns:
            str: PostgreSQL connection URL with psycopg2 driver
        """
        return (
            f"postgresql://{self.database_user}:{self.database_password}"
            f"@{self.database_host}:{self.database_port}/{self.database_name}"
        )

    # ==========================================================================
    # Redis Settings
    # ==========================================================================
    redis_host: str = Field(
        default="localhost",
        description="Redis server hostname"
    )
    redis_port: int = Field(
        default=6379,
        description="Redis server port"
    )
    redis_password: Optional[str] = Field(
        default=None,
        description="Redis password (optional)"
    )
    redis_db: int = Field(
        default=0,
        description="Redis database number"
    )
    redis_cache_ttl: int = Field(
        default=3600,
        description="Default cache TTL in seconds"
    )

    @property
    def redis_url(self) -> str:
        """
        Construct the Redis connection URL.

        Returns:
            str: Redis connection URL
        """
        if self.redis_password:
            return f"redis://:{self.redis_password}@{self.redis_host}:{self.redis_port}/{self.redis_db}"
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"

    # ==========================================================================
    # Security Settings
    # ==========================================================================
    secret_key: str = Field(
        default="your-super-secret-key-change-in-production",
        description="Secret key for JWT encoding (change in production!)"
    )
    algorithm: str = Field(
        default="HS256",
        description="JWT encoding algorithm"
    )
    access_token_expire_minutes: int = Field(
        default=30,
        description="Access token expiration time in minutes"
    )
    refresh_token_expire_days: int = Field(
        default=7,
        description="Refresh token expiration time in days"
    )

    # CORS Settings
    cors_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:5173"],
        description="Allowed CORS origins"
    )
    cors_allow_credentials: bool = Field(
        default=True,
        description="Allow credentials in CORS requests"
    )
    cors_allow_methods: List[str] = Field(
        default=["*"],
        description="Allowed HTTP methods for CORS"
    )
    cors_allow_headers: List[str] = Field(
        default=["*"],
        description="Allowed headers for CORS"
    )

    # ==========================================================================
    # LLM Settings (AI Integration)
    # ==========================================================================
    openai_api_key: Optional[str] = Field(
        default=None,
        description="OpenAI API key for GPT models"
    )
    anthropic_api_key: Optional[str] = Field(
        default=None,
        description="Anthropic API key for Claude models"
    )
    llm_provider: str = Field(
        default="openai",
        description="Default LLM provider: openai, anthropic"
    )
    llm_model: str = Field(
        default="gpt-4-turbo-preview",
        description="Default LLM model identifier"
    )
    llm_temperature: float = Field(
        default=0.7,
        description="LLM temperature for response generation"
    )
    llm_max_tokens: int = Field(
        default=4096,
        description="Maximum tokens in LLM response"
    )

    # ==========================================================================
    # Celery Settings (Task Queue)
    # ==========================================================================
    celery_broker_url: Optional[str] = Field(
        default=None,
        description="Celery broker URL (defaults to redis_url)"
    )
    celery_result_backend: Optional[str] = Field(
        default=None,
        description="Celery result backend URL"
    )

    @property
    def celery_broker(self) -> str:
        """Get Celery broker URL, defaulting to Redis."""
        return self.celery_broker_url or self.redis_url

    @property
    def celery_backend(self) -> str:
        """Get Celery result backend URL, defaulting to Redis."""
        return self.celery_result_backend or self.redis_url

    # ==========================================================================
    # File Storage Settings
    # ==========================================================================
    upload_dir: str = Field(
        default="./uploads",
        description="Directory for uploaded files"
    )
    max_upload_size: int = Field(
        default=52428800,  # 50MB
        description="Maximum upload file size in bytes"
    )
    allowed_extensions: List[str] = Field(
        default=[".xlsx", ".xls", ".csv", ".pdf", ".docx", ".doc"],
        description="Allowed file extensions for upload"
    )

    # ==========================================================================
    # OBE Analysis Settings
    # ==========================================================================
    obe_attainment_threshold: float = Field(
        default=0.6,
        description="Minimum attainment threshold (60%)"
    )
    obe_excellent_threshold: float = Field(
        default=0.8,
        description="Excellent attainment threshold (80%)"
    )
    obe_default_clo_weight: float = Field(
        default=1.0,
        description="Default weight for CLO-PLO mapping"
    )
    obe_bloom_levels: List[str] = Field(
        default=[
            "Remember",
            "Understand",
            "Apply",
            "Analyze",
            "Evaluate",
            "Create"
        ],
        description="Bloom's Taxonomy cognitive levels"
    )

    # ==========================================================================
    # Logging Settings
    # ==========================================================================
    log_level: str = Field(
        default="INFO",
        description="Logging level"
    )
    log_format: str = Field(
        default="json",
        description="Log format: json or text"
    )

    @field_validator("environment")
    @classmethod
    def validate_environment(cls, v: str) -> str:
        """Validate environment value."""
        allowed = ["development", "staging", "production", "testing"]
        if v not in allowed:
            raise ValueError(f"Environment must be one of: {allowed}")
        return v

    @field_validator("obe_attainment_threshold", "obe_excellent_threshold")
    @classmethod
    def validate_threshold(cls, v: float) -> float:
        """Validate threshold values are between 0 and 1."""
        if not 0 <= v <= 1:
            raise ValueError("Threshold must be between 0 and 1")
        return v


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached application settings.

    Uses LRU cache to ensure settings are loaded only once and reused
    throughout the application lifecycle.

    Returns:
        Settings: Application settings instance

    Example:
        >>> settings = get_settings()
        >>> print(settings.app_name)
        'OBE Attainment Analysis System'
    """
    return Settings()


# Export commonly used settings instance
settings = get_settings()
