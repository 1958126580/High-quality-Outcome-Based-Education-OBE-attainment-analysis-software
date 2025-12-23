"""
User Management API Routes.

Author: OBE Analysis Team
Version: 1.0.0
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from app.core.database import get_db
from app.core.security import UserRole

router = APIRouter()


class UserUpdate(BaseModel):
    """Schema for updating user."""
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None


class UserListResponse(BaseModel):
    """Schema for user list response."""
    id: int
    email: str
    username: str
    full_name: str
    role: str
    is_active: bool
    created_at: datetime


@router.get("/", response_model=List[UserListResponse], summary="List users")
async def list_users(
    role: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db)
):
    """List all users with optional filters."""
    return [
        UserListResponse(
            id=1, email="admin@university.edu", username="admin",
            full_name="Administrator", role="admin", is_active=True,
            created_at=datetime.utcnow()
        )
    ]


@router.get("/{user_id}", response_model=UserListResponse, summary="Get user by ID")
async def get_user(user_id: int, db: AsyncSession = Depends(get_db)):
    """Get a specific user by ID."""
    return UserListResponse(
        id=user_id, email="user@university.edu", username="user",
        full_name="Test User", role="instructor", is_active=True,
        created_at=datetime.utcnow()
    )


@router.put("/{user_id}", response_model=UserListResponse, summary="Update user")
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a user's information."""
    return UserListResponse(
        id=user_id, email="updated@university.edu", username="user",
        full_name=user_update.full_name or "Updated User",
        role=user_update.role.value if user_update.role else "instructor",
        is_active=user_update.is_active if user_update.is_active is not None else True,
        created_at=datetime.utcnow()
    )


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete user")
async def delete_user(user_id: int, db: AsyncSession = Depends(get_db)):
    """Delete a user."""
    return None
