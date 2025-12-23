"""
API Tests for Authentication Endpoints.

This module contains comprehensive tests for the authentication API,
including registration, login, token refresh, and password management.

Author: OBE Analysis Team
Version: 1.0.0
"""

import pytest
from httpx import AsyncClient
from fastapi import status


# =============================================================================
# Registration Tests
# =============================================================================

class TestUserRegistration:
    """Tests for user registration endpoint."""

    @pytest.mark.asyncio
    async def test_register_new_user_success(
        self,
        client: AsyncClient,
        sample_user_data: dict,
    ):
        """Test successful user registration."""
        response = await client.post(
            "/api/v1/auth/register",
            json=sample_user_data,
        )

        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["email"] == sample_user_data["email"]
        assert data["username"] == sample_user_data["username"]
        assert "password" not in data
        assert "hashed_password" not in data

    @pytest.mark.asyncio
    async def test_register_duplicate_email_fails(
        self,
        client: AsyncClient,
        sample_user_data: dict,
    ):
        """Test registration with duplicate email fails."""
        # First registration
        await client.post("/api/v1/auth/register", json=sample_user_data)

        # Duplicate registration
        response = await client.post(
            "/api/v1/auth/register",
            json=sample_user_data,
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    @pytest.mark.asyncio
    async def test_register_invalid_email_format(self, client: AsyncClient):
        """Test registration with invalid email format fails."""
        invalid_user = {
            "email": "invalid-email",
            "username": "testuser",
            "password": "SecurePass123!",
            "full_name": "Test User",
        }

        response = await client.post(
            "/api/v1/auth/register",
            json=invalid_user,
        )

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    @pytest.mark.asyncio
    async def test_register_weak_password_fails(self, client: AsyncClient):
        """Test registration with weak password fails."""
        weak_password_user = {
            "email": "test@university.edu",
            "username": "testuser",
            "password": "123",  # Too weak
            "full_name": "Test User",
        }

        response = await client.post(
            "/api/v1/auth/register",
            json=weak_password_user,
        )

        assert response.status_code in [
            status.HTTP_400_BAD_REQUEST,
            status.HTTP_422_UNPROCESSABLE_ENTITY,
        ]

    @pytest.mark.asyncio
    async def test_register_missing_required_fields(self, client: AsyncClient):
        """Test registration with missing required fields fails."""
        incomplete_user = {
            "email": "test@university.edu",
            # Missing username, password, full_name
        }

        response = await client.post(
            "/api/v1/auth/register",
            json=incomplete_user,
        )

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


# =============================================================================
# Login Tests
# =============================================================================

class TestUserLogin:
    """Tests for user login endpoint."""

    @pytest.mark.asyncio
    async def test_login_success(
        self,
        client: AsyncClient,
        sample_user_data: dict,
    ):
        """Test successful user login."""
        # Register user first
        await client.post("/api/v1/auth/register", json=sample_user_data)

        # Login
        response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": sample_user_data["email"],
                "password": sample_user_data["password"],
            },
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    @pytest.mark.asyncio
    async def test_login_wrong_password_fails(
        self,
        client: AsyncClient,
        sample_user_data: dict,
    ):
        """Test login with wrong password fails."""
        # Register user first
        await client.post("/api/v1/auth/register", json=sample_user_data)

        # Login with wrong password
        response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": sample_user_data["email"],
                "password": "WrongPassword123!",
            },
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_login_nonexistent_user_fails(self, client: AsyncClient):
        """Test login with non-existent user fails."""
        response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": "nonexistent@university.edu",
                "password": "SomePassword123!",
            },
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_login_returns_valid_jwt(
        self,
        client: AsyncClient,
        sample_user_data: dict,
    ):
        """Test that login returns a valid JWT token."""
        # Register and login
        await client.post("/api/v1/auth/register", json=sample_user_data)
        response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": sample_user_data["email"],
                "password": sample_user_data["password"],
            },
        )

        data = response.json()
        access_token = data["access_token"]

        # Token should have three parts (header.payload.signature)
        assert len(access_token.split(".")) == 3


# =============================================================================
# Token Refresh Tests
# =============================================================================

class TestTokenRefresh:
    """Tests for token refresh endpoint."""

    @pytest.mark.asyncio
    async def test_refresh_token_success(
        self,
        client: AsyncClient,
        sample_user_data: dict,
    ):
        """Test successful token refresh."""
        # Register and login
        await client.post("/api/v1/auth/register", json=sample_user_data)
        login_response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": sample_user_data["email"],
                "password": sample_user_data["password"],
            },
        )

        refresh_token = login_response.json()["refresh_token"]

        # Refresh token
        response = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": refresh_token},
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data

    @pytest.mark.asyncio
    async def test_refresh_invalid_token_fails(self, client: AsyncClient):
        """Test refresh with invalid token fails."""
        response = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": "invalid-token"},
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


# =============================================================================
# Protected Endpoint Tests
# =============================================================================

class TestProtectedEndpoints:
    """Tests for protected endpoint access."""

    @pytest.mark.asyncio
    async def test_access_protected_endpoint_with_token(
        self,
        client: AsyncClient,
        sample_user_data: dict,
    ):
        """Test accessing protected endpoint with valid token."""
        # Register and login
        await client.post("/api/v1/auth/register", json=sample_user_data)
        login_response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": sample_user_data["email"],
                "password": sample_user_data["password"],
            },
        )

        access_token = login_response.json()["access_token"]

        # Access protected endpoint
        response = await client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {access_token}"},
        )

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["email"] == sample_user_data["email"]

    @pytest.mark.asyncio
    async def test_access_protected_endpoint_without_token(
        self,
        client: AsyncClient,
    ):
        """Test accessing protected endpoint without token fails."""
        response = await client.get("/api/v1/auth/me")

        assert response.status_code == status.HTTP_401_UNAUTHORIZED

    @pytest.mark.asyncio
    async def test_access_protected_endpoint_with_invalid_token(
        self,
        client: AsyncClient,
    ):
        """Test accessing protected endpoint with invalid token fails."""
        response = await client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer invalid-token"},
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED


# =============================================================================
# Password Management Tests
# =============================================================================

class TestPasswordManagement:
    """Tests for password change and reset functionality."""

    @pytest.mark.asyncio
    async def test_change_password_success(
        self,
        client: AsyncClient,
        sample_user_data: dict,
    ):
        """Test successful password change."""
        # Register and login
        await client.post("/api/v1/auth/register", json=sample_user_data)
        login_response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": sample_user_data["email"],
                "password": sample_user_data["password"],
            },
        )

        access_token = login_response.json()["access_token"]

        # Change password
        response = await client.post(
            "/api/v1/auth/change-password",
            headers={"Authorization": f"Bearer {access_token}"},
            json={
                "current_password": sample_user_data["password"],
                "new_password": "NewSecurePass456!",
            },
        )

        assert response.status_code == status.HTTP_200_OK

        # Verify old password no longer works
        old_login = await client.post(
            "/api/v1/auth/login",
            data={
                "username": sample_user_data["email"],
                "password": sample_user_data["password"],
            },
        )
        assert old_login.status_code == status.HTTP_401_UNAUTHORIZED

        # Verify new password works
        new_login = await client.post(
            "/api/v1/auth/login",
            data={
                "username": sample_user_data["email"],
                "password": "NewSecurePass456!",
            },
        )
        assert new_login.status_code == status.HTTP_200_OK

    @pytest.mark.asyncio
    async def test_change_password_wrong_current_fails(
        self,
        client: AsyncClient,
        sample_user_data: dict,
    ):
        """Test password change with wrong current password fails."""
        # Register and login
        await client.post("/api/v1/auth/register", json=sample_user_data)
        login_response = await client.post(
            "/api/v1/auth/login",
            data={
                "username": sample_user_data["email"],
                "password": sample_user_data["password"],
            },
        )

        access_token = login_response.json()["access_token"]

        # Try to change with wrong current password
        response = await client.post(
            "/api/v1/auth/change-password",
            headers={"Authorization": f"Bearer {access_token}"},
            json={
                "current_password": "WrongPassword123!",
                "new_password": "NewSecurePass456!",
            },
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    @pytest.mark.asyncio
    async def test_password_reset_request(self, client: AsyncClient):
        """Test password reset request."""
        response = await client.post(
            "/api/v1/auth/forgot-password",
            json={"email": "test@university.edu"},
        )

        # Should return 200 even if email doesn't exist (security)
        assert response.status_code == status.HTTP_200_OK
