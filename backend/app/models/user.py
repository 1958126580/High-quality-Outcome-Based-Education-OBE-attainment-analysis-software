"""
User Model for OBE Attainment Analysis System.

This module defines the User model for authentication and authorization.
Users can have different roles with varying permissions for accessing
system features.

Role Hierarchy:
    - Admin: Full system access
    - Coordinator: Program-level management
    - Instructor: Course-level access
    - Student: View own results only
    - Viewer: Read-only access

Author: OBE Analysis Team
Version: 1.0.0
"""

from datetime import datetime
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, DateTime, Enum, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.security import UserRole

if TYPE_CHECKING:
    from app.models.academic import Course, Department


class User(Base):
    """
    User model for authentication and authorization.

    This model represents system users including administrators,
    coordinators, instructors, students, and viewers. Each user
    has a role that determines their access permissions.

    Attributes:
        id: Primary key identifier
        email: Unique email address for login
        username: Unique display name
        hashed_password: Bcrypt-hashed password
        full_name: User's full display name
        role: User role for authorization
        is_active: Whether the account is active
        is_verified: Whether email has been verified
        department_id: Associated department (optional)
        last_login: Timestamp of last successful login
        created_at: Account creation timestamp
        updated_at: Last update timestamp

    Relationships:
        department: Associated department entity
        courses: Courses taught (for instructors)

    Example:
        >>> user = User(
        ...     email="instructor@university.edu",
        ...     username="john_doe",
        ...     full_name="John Doe",
        ...     role=UserRole.INSTRUCTOR
        ... )
    """

    __tablename__ = "users"

    # ==========================================================================
    # Primary Key
    # ==========================================================================
    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
        comment="Primary key identifier"
    )

    # ==========================================================================
    # Authentication Fields
    # ==========================================================================
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
        comment="Unique email address for login"
    )
    username: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        index=True,
        nullable=False,
        comment="Unique username for display"
    )
    hashed_password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Bcrypt-hashed password"
    )

    # ==========================================================================
    # Profile Fields
    # ==========================================================================
    full_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="User's full display name"
    )
    avatar_url: Mapped[Optional[str]] = mapped_column(
        String(500),
        nullable=True,
        comment="URL to user's profile picture"
    )
    bio: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
        comment="User biography or description"
    )
    phone: Mapped[Optional[str]] = mapped_column(
        String(20),
        nullable=True,
        comment="Contact phone number"
    )

    # ==========================================================================
    # Authorization Fields
    # ==========================================================================
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole),
        default=UserRole.VIEWER,
        nullable=False,
        index=True,
        comment="User role for authorization"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        comment="Whether the account is active"
    )
    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        comment="Whether email has been verified"
    )
    is_superuser: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        comment="Whether user has superuser privileges"
    )

    # ==========================================================================
    # Department Association (Optional)
    # ==========================================================================
    department_id: Mapped[Optional[int]] = mapped_column(
        nullable=True,
        comment="Associated department ID"
    )

    # ==========================================================================
    # Timestamps
    # ==========================================================================
    last_login: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="Timestamp of last successful login"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        comment="Account creation timestamp"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
        comment="Last update timestamp"
    )

    # ==========================================================================
    # Relationships
    # ==========================================================================
    # Note: Relationships are defined with string references to avoid
    # circular import issues. They will be resolved at runtime.

    # ==========================================================================
    # Methods
    # ==========================================================================

    def __repr__(self) -> str:
        """Return string representation of the user."""
        return f"<User(id={self.id}, email='{self.email}', role='{self.role.value}')>"

    @property
    def is_admin(self) -> bool:
        """Check if user has admin role."""
        return self.role == UserRole.ADMIN or self.is_superuser

    @property
    def is_instructor(self) -> bool:
        """Check if user has instructor role or higher."""
        return self.role in [UserRole.ADMIN, UserRole.COORDINATOR, UserRole.INSTRUCTOR]

    @property
    def display_role(self) -> str:
        """Get human-readable role name."""
        role_names = {
            UserRole.ADMIN: "Administrator",
            UserRole.COORDINATOR: "Program Coordinator",
            UserRole.INSTRUCTOR: "Instructor",
            UserRole.STUDENT: "Student",
            UserRole.VIEWER: "Viewer",
        }
        return role_names.get(self.role, "Unknown")
