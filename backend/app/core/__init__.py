"""
Core Module for OBE Attainment Analysis System.

This module provides core functionality shared across the application:
    - Configuration management
    - Database connection handling
    - Security and authentication
    - Logging setup

Author: OBE Analysis Team
Version: 1.0.0
"""

from app.core.config import Settings, get_settings, settings
from app.core.database import (
    AsyncSessionLocal,
    Base,
    check_db_connection,
    close_db,
    engine,
    get_db,
    get_db_context,
    init_db,
)
from app.core.security import (
    Permission,
    TokenPayload,
    TokenResponse,
    UserRole,
    create_access_token,
    create_refresh_token,
    create_token_pair,
    decode_token,
    get_current_user_token,
    hash_password,
    require_permission,
    require_role,
    verify_password,
)

__all__ = [
    # Config
    "Settings",
    "get_settings",
    "settings",
    # Database
    "Base",
    "engine",
    "AsyncSessionLocal",
    "get_db",
    "get_db_context",
    "init_db",
    "close_db",
    "check_db_connection",
    # Security
    "hash_password",
    "verify_password",
    "create_access_token",
    "create_refresh_token",
    "create_token_pair",
    "decode_token",
    "get_current_user_token",
    "require_role",
    "require_permission",
    "UserRole",
    "Permission",
    "TokenPayload",
    "TokenResponse",
]
