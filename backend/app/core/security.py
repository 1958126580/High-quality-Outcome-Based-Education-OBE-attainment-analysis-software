"""
Security Module for OBE Attainment Analysis System.

This module provides comprehensive security functionality including:
    - Password hashing using bcrypt
    - JWT token generation and validation
    - Authentication dependencies for FastAPI
    - Role-based access control (RBAC)

Security Best Practices Implemented:
    - Passwords are never stored in plain text
    - JWT tokens have configurable expiration
    - Refresh tokens enable secure session extension
    - Rate limiting prevents brute force attacks

Author: OBE Analysis Team
Version: 1.0.0
"""

from datetime import datetime, timedelta
from enum import Enum
from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel

from app.core.config import settings

# =============================================================================
# Password Hashing Configuration
# =============================================================================

# CryptContext for password hashing using bcrypt
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__rounds=12  # Configurable work factor for bcrypt
)


# =============================================================================
# Security Bearer Token Scheme
# =============================================================================

# HTTP Bearer token authentication scheme
security_scheme = HTTPBearer(
    scheme_name="JWT",
    description="Enter your JWT access token",
    auto_error=True
)


# =============================================================================
# User Roles and Permissions
# =============================================================================


class UserRole(str, Enum):
    """
    Enumeration of user roles in the system.

    Roles follow a hierarchical permission model:
        - ADMIN: Full system access, user management
        - INSTRUCTOR: Course management, grading, analysis
        - STUDENT: View own results, limited access
        - VIEWER: Read-only access to reports

    Example:
        >>> user.role = UserRole.INSTRUCTOR
        >>> if user.role == UserRole.ADMIN:
        ...     print("Full access granted")
    """
    ADMIN = "admin"
    INSTRUCTOR = "instructor"
    COORDINATOR = "coordinator"
    STUDENT = "student"
    VIEWER = "viewer"


class Permission(str, Enum):
    """
    Fine-grained permissions for access control.

    Permissions can be combined for flexible access control.
    Each role has a default set of permissions.
    """
    # User Management
    USER_CREATE = "user:create"
    USER_READ = "user:read"
    USER_UPDATE = "user:update"
    USER_DELETE = "user:delete"

    # Course Management
    COURSE_CREATE = "course:create"
    COURSE_READ = "course:read"
    COURSE_UPDATE = "course:update"
    COURSE_DELETE = "course:delete"

    # Student Data
    STUDENT_DATA_CREATE = "student_data:create"
    STUDENT_DATA_READ = "student_data:read"
    STUDENT_DATA_UPDATE = "student_data:update"
    STUDENT_DATA_DELETE = "student_data:delete"

    # Analysis
    ANALYSIS_RUN = "analysis:run"
    ANALYSIS_VIEW = "analysis:view"
    ANALYSIS_EXPORT = "analysis:export"

    # Reports
    REPORT_CREATE = "report:create"
    REPORT_VIEW = "report:view"
    REPORT_EXPORT = "report:export"

    # System
    SYSTEM_SETTINGS = "system:settings"
    SYSTEM_LOGS = "system:logs"


# Role to permissions mapping
ROLE_PERMISSIONS: dict[UserRole, set[Permission]] = {
    UserRole.ADMIN: set(Permission),  # All permissions
    UserRole.COORDINATOR: {
        Permission.USER_READ,
        Permission.COURSE_CREATE,
        Permission.COURSE_READ,
        Permission.COURSE_UPDATE,
        Permission.STUDENT_DATA_CREATE,
        Permission.STUDENT_DATA_READ,
        Permission.STUDENT_DATA_UPDATE,
        Permission.ANALYSIS_RUN,
        Permission.ANALYSIS_VIEW,
        Permission.ANALYSIS_EXPORT,
        Permission.REPORT_CREATE,
        Permission.REPORT_VIEW,
        Permission.REPORT_EXPORT,
    },
    UserRole.INSTRUCTOR: {
        Permission.COURSE_READ,
        Permission.COURSE_UPDATE,
        Permission.STUDENT_DATA_CREATE,
        Permission.STUDENT_DATA_READ,
        Permission.STUDENT_DATA_UPDATE,
        Permission.ANALYSIS_RUN,
        Permission.ANALYSIS_VIEW,
        Permission.REPORT_VIEW,
        Permission.REPORT_EXPORT,
    },
    UserRole.STUDENT: {
        Permission.COURSE_READ,
        Permission.STUDENT_DATA_READ,
        Permission.ANALYSIS_VIEW,
        Permission.REPORT_VIEW,
    },
    UserRole.VIEWER: {
        Permission.COURSE_READ,
        Permission.ANALYSIS_VIEW,
        Permission.REPORT_VIEW,
    },
}


# =============================================================================
# Token Models
# =============================================================================


class TokenPayload(BaseModel):
    """
    JWT token payload structure.

    Attributes:
        sub: Subject (user ID or email)
        exp: Expiration timestamp
        iat: Issued at timestamp
        type: Token type (access or refresh)
        role: User role for authorization
    """
    sub: str
    exp: datetime
    iat: datetime
    type: str = "access"
    role: Optional[str] = None
    permissions: Optional[list[str]] = None


class TokenResponse(BaseModel):
    """
    Token response structure for authentication endpoints.

    Attributes:
        access_token: JWT access token for API authentication
        refresh_token: JWT refresh token for obtaining new access tokens
        token_type: Token type (always "bearer")
        expires_in: Token expiration time in seconds
    """
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


# =============================================================================
# Password Functions
# =============================================================================


def hash_password(password: str) -> str:
    """
    Hash a plain text password using bcrypt.

    Args:
        password: Plain text password to hash

    Returns:
        str: Bcrypt hash of the password

    Example:
        >>> hashed = hash_password("secure_password123")
        >>> print(hashed)  # $2b$12$...
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain text password against a hashed password.

    Args:
        plain_password: Plain text password to verify
        hashed_password: Bcrypt hash to compare against

    Returns:
        bool: True if password matches, False otherwise

    Example:
        >>> hashed = hash_password("secure_password123")
        >>> verify_password("secure_password123", hashed)
        True
        >>> verify_password("wrong_password", hashed)
        False
    """
    return pwd_context.verify(plain_password, hashed_password)


# =============================================================================
# JWT Token Functions
# =============================================================================


def create_access_token(
    subject: str,
    role: UserRole = UserRole.VIEWER,
    expires_delta: Optional[timedelta] = None,
    additional_claims: Optional[dict] = None
) -> str:
    """
    Create a JWT access token.

    Args:
        subject: Token subject (typically user ID or email)
        role: User role for authorization
        expires_delta: Optional custom expiration time
        additional_claims: Optional additional JWT claims

    Returns:
        str: Encoded JWT access token

    Example:
        >>> token = create_access_token(
        ...     subject="user@example.com",
        ...     role=UserRole.INSTRUCTOR
        ... )
    """
    now = datetime.utcnow()
    expire = now + (
        expires_delta
        if expires_delta
        else timedelta(minutes=settings.access_token_expire_minutes)
    )

    # Get permissions for role
    permissions = [p.value for p in ROLE_PERMISSIONS.get(role, set())]

    payload = {
        "sub": str(subject),
        "exp": expire,
        "iat": now,
        "type": "access",
        "role": role.value,
        "permissions": permissions,
    }

    if additional_claims:
        payload.update(additional_claims)

    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def create_refresh_token(
    subject: str,
    expires_delta: Optional[timedelta] = None
) -> str:
    """
    Create a JWT refresh token.

    Refresh tokens have longer expiration and limited payload.
    They can only be used to obtain new access tokens.

    Args:
        subject: Token subject (typically user ID or email)
        expires_delta: Optional custom expiration time

    Returns:
        str: Encoded JWT refresh token

    Example:
        >>> refresh_token = create_refresh_token(subject="user@example.com")
    """
    now = datetime.utcnow()
    expire = now + (
        expires_delta
        if expires_delta
        else timedelta(days=settings.refresh_token_expire_days)
    )

    payload = {
        "sub": str(subject),
        "exp": expire,
        "iat": now,
        "type": "refresh",
    }

    return jwt.encode(payload, settings.secret_key, algorithm=settings.algorithm)


def decode_token(token: str) -> TokenPayload:
    """
    Decode and validate a JWT token.

    Args:
        token: JWT token string to decode

    Returns:
        TokenPayload: Decoded token payload

    Raises:
        HTTPException: If token is invalid or expired

    Example:
        >>> payload = decode_token(token)
        >>> print(payload.sub)  # user@example.com
    """
    try:
        payload = jwt.decode(
            token,
            settings.secret_key,
            algorithms=[settings.algorithm]
        )
        return TokenPayload(**payload)
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )


# =============================================================================
# Authentication Dependencies
# =============================================================================


async def get_current_user_token(
    credentials: HTTPAuthorizationCredentials = Depends(security_scheme)
) -> TokenPayload:
    """
    FastAPI dependency to get and validate the current user's token.

    This dependency extracts the JWT token from the Authorization header,
    validates it, and returns the decoded payload.

    Args:
        credentials: HTTP Bearer credentials from request

    Returns:
        TokenPayload: Decoded and validated token payload

    Raises:
        HTTPException: If token is missing, invalid, or expired

    Usage:
        >>> @router.get("/protected")
        ... async def protected_route(
        ...     token: TokenPayload = Depends(get_current_user_token)
        ... ):
        ...     return {"user": token.sub}
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    payload = decode_token(token)

    # Verify token type
    if payload.type != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token type. Access token required.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return payload


def require_role(required_roles: list[UserRole]):
    """
    Create a dependency that requires specific user roles.

    This factory function creates a FastAPI dependency that checks
    if the current user has one of the required roles.

    Args:
        required_roles: List of roles that are allowed access

    Returns:
        Callable: FastAPI dependency function

    Example:
        >>> @router.delete("/course/{id}")
        ... async def delete_course(
        ...     id: int,
        ...     token: TokenPayload = Depends(
        ...         require_role([UserRole.ADMIN, UserRole.COORDINATOR])
        ...     )
        ... ):
        ...     # Only admins and coordinators can delete courses
        ...     pass
    """
    async def role_checker(
        token: TokenPayload = Depends(get_current_user_token)
    ) -> TokenPayload:
        user_role = UserRole(token.role) if token.role else None

        if user_role not in required_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required roles: {[r.value for r in required_roles]}",
            )

        return token

    return role_checker


def require_permission(required_permissions: list[Permission]):
    """
    Create a dependency that requires specific permissions.

    Args:
        required_permissions: List of permissions required for access

    Returns:
        Callable: FastAPI dependency function

    Example:
        >>> @router.post("/analysis/run")
        ... async def run_analysis(
        ...     token: TokenPayload = Depends(
        ...         require_permission([Permission.ANALYSIS_RUN])
        ...     )
        ... ):
        ...     # Only users with ANALYSIS_RUN permission can execute
        ...     pass
    """
    async def permission_checker(
        token: TokenPayload = Depends(get_current_user_token)
    ) -> TokenPayload:
        user_permissions = set(token.permissions or [])
        required = {p.value for p in required_permissions}

        if not required.issubset(user_permissions):
            missing = required - user_permissions
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing permissions: {list(missing)}",
            )

        return token

    return permission_checker


# =============================================================================
# Utility Functions
# =============================================================================


def create_token_pair(subject: str, role: UserRole) -> TokenResponse:
    """
    Create both access and refresh tokens for a user.

    This is a convenience function for user login that creates
    both tokens and returns them in a structured response.

    Args:
        subject: User identifier (ID or email)
        role: User role for authorization

    Returns:
        TokenResponse: Both tokens with expiration info

    Example:
        >>> tokens = create_token_pair("user@example.com", UserRole.INSTRUCTOR)
        >>> print(tokens.access_token)
    """
    access_token = create_access_token(subject=subject, role=role)
    refresh_token = create_refresh_token(subject=subject)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.access_token_expire_minutes * 60,
    )
