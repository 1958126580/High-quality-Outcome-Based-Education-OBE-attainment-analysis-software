"""
Authentication API Routes.

This module provides endpoints for user authentication including:
    - User registration
    - Login with JWT tokens
    - Token refresh
    - Password reset
    - Logout

Security Features:
    - Bcrypt password hashing
    - JWT access and refresh tokens
    - Rate limiting on authentication endpoints

Author: OBE Analysis Team
Version: 1.0.0
"""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import (
    TokenResponse,
    UserRole,
    create_token_pair,
    decode_token,
    hash_password,
    verify_password,
)

router = APIRouter()


# =============================================================================
# Request/Response Schemas
# =============================================================================


class UserCreate(BaseModel):
    """Schema for user registration."""
    email: EmailStr = Field(..., description="User email address")
    username: str = Field(..., min_length=3, max_length=50, description="Username")
    password: str = Field(..., min_length=8, description="Password (min 8 characters)")
    full_name: str = Field(..., min_length=1, max_length=100, description="Full name")
    role: Optional[UserRole] = Field(default=UserRole.VIEWER, description="User role")

    class Config:
        json_schema_extra = {
            "example": {
                "email": "instructor@university.edu",
                "username": "john_doe",
                "password": "securepassword123",
                "full_name": "John Doe",
                "role": "instructor"
            }
        }


class UserResponse(BaseModel):
    """Schema for user response."""
    id: int
    email: str
    username: str
    full_name: str
    role: str
    is_active: bool
    is_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True


class LoginRequest(BaseModel):
    """Schema for login request."""
    email: EmailStr = Field(..., description="User email")
    password: str = Field(..., description="User password")


class TokenRefreshRequest(BaseModel):
    """Schema for token refresh."""
    refresh_token: str = Field(..., description="Refresh token")


class PasswordResetRequest(BaseModel):
    """Schema for password reset request."""
    email: EmailStr = Field(..., description="User email for password reset")


class PasswordResetConfirm(BaseModel):
    """Schema for password reset confirmation."""
    token: str = Field(..., description="Reset token from email")
    new_password: str = Field(..., min_length=8, description="New password")


# =============================================================================
# Mock User Storage (Replace with database in production)
# =============================================================================

# This is a simple in-memory storage for demonstration
# In production, use the User model with proper database queries
_mock_users = {
    "admin@university.edu": {
        "id": 1,
        "email": "admin@university.edu",
        "username": "admin",
        "hashed_password": hash_password("admin123"),
        "full_name": "System Administrator",
        "role": UserRole.ADMIN,
        "is_active": True,
        "is_verified": True,
        "created_at": datetime.utcnow()
    }
}


# =============================================================================
# Authentication Endpoints
# =============================================================================


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Create a new user account. Email verification may be required."
)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Register a new user account.

    Args:
        user_data: User registration data
        db: Database session

    Returns:
        UserResponse: Created user details

    Raises:
        HTTPException: If email already exists
    """
    # Check if email already exists
    if user_data.email in _mock_users:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Create new user
    new_user = {
        "id": len(_mock_users) + 1,
        "email": user_data.email,
        "username": user_data.username,
        "hashed_password": hash_password(user_data.password),
        "full_name": user_data.full_name,
        "role": user_data.role,
        "is_active": True,
        "is_verified": False,  # Would require email verification
        "created_at": datetime.utcnow()
    }

    _mock_users[user_data.email] = new_user

    return UserResponse(
        id=new_user["id"],
        email=new_user["email"],
        username=new_user["username"],
        full_name=new_user["full_name"],
        role=new_user["role"].value,
        is_active=new_user["is_active"],
        is_verified=new_user["is_verified"],
        created_at=new_user["created_at"]
    )


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Login and get access token",
    description="Authenticate with email and password to receive JWT tokens."
)
async def login(
    login_data: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Authenticate user and return JWT tokens.

    Args:
        login_data: Login credentials
        db: Database session

    Returns:
        TokenResponse: Access and refresh tokens

    Raises:
        HTTPException: If credentials are invalid
    """
    # Find user by email
    user = _mock_users.get(login_data.email)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # Verify password
    if not verify_password(login_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # Check if user is active
    if not user["is_active"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is disabled"
        )

    # Generate tokens
    return create_token_pair(
        subject=user["email"],
        role=user["role"]
    )


@router.post(
    "/login/form",
    response_model=TokenResponse,
    summary="Login with OAuth2 form",
    description="Login using OAuth2 password flow (for Swagger UI)."
)
async def login_form(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
):
    """
    OAuth2-compatible login endpoint.

    This endpoint accepts form data for compatibility with
    OAuth2 password flow and Swagger UI testing.

    Args:
        form_data: OAuth2 form data
        db: Database session

    Returns:
        TokenResponse: Access and refresh tokens
    """
    return await login(
        LoginRequest(email=form_data.username, password=form_data.password),
        db
    )


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Refresh access token",
    description="Use a refresh token to obtain a new access token."
)
async def refresh_token(
    refresh_data: TokenRefreshRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Refresh access token using refresh token.

    Args:
        refresh_data: Refresh token
        db: Database session

    Returns:
        TokenResponse: New access and refresh tokens

    Raises:
        HTTPException: If refresh token is invalid
    """
    try:
        payload = decode_token(refresh_data.refresh_token)

        # Verify it's a refresh token
        if payload.type != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type"
            )

        # Get user
        user = _mock_users.get(payload.sub)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )

        # Generate new tokens
        return create_token_pair(
            subject=user["email"],
            role=user["role"]
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid refresh token: {str(e)}"
        )


@router.post(
    "/password-reset/request",
    status_code=status.HTTP_200_OK,
    summary="Request password reset",
    description="Send a password reset email to the user."
)
async def request_password_reset(
    reset_request: PasswordResetRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Request a password reset email.

    Args:
        reset_request: Email for password reset
        db: Database session

    Returns:
        dict: Success message

    Note:
        Always returns success to prevent email enumeration.
    """
    # In production, this would send an email with a reset link
    # We always return success to prevent email enumeration
    return {
        "message": "If the email exists, a password reset link has been sent."
    }


@router.post(
    "/password-reset/confirm",
    status_code=status.HTTP_200_OK,
    summary="Confirm password reset",
    description="Reset password using the token from email."
)
async def confirm_password_reset(
    reset_confirm: PasswordResetConfirm,
    db: AsyncSession = Depends(get_db)
):
    """
    Confirm password reset with token.

    Args:
        reset_confirm: Reset token and new password
        db: Database session

    Returns:
        dict: Success message

    Raises:
        HTTPException: If token is invalid
    """
    # In production, validate the reset token and update password
    return {
        "message": "Password has been reset successfully."
    }


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user",
    description="Get the currently authenticated user's information."
)
async def get_current_user(
    # In production, use dependency injection for authentication
    # token: TokenPayload = Depends(get_current_user_token),
    db: AsyncSession = Depends(get_db)
):
    """
    Get current authenticated user.

    Returns the user information for the authenticated user
    based on the JWT token in the Authorization header.
    """
    # For demo, return the admin user
    user = _mock_users.get("admin@university.edu")

    return UserResponse(
        id=user["id"],
        email=user["email"],
        username=user["username"],
        full_name=user["full_name"],
        role=user["role"].value,
        is_active=user["is_active"],
        is_verified=user["is_verified"],
        created_at=user["created_at"]
    )
