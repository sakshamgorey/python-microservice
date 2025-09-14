import pytest
from fastapi.testclient import TestClient
from app.models import UserRole

class TestUserRegistration:
    def test_register_user_success(self, client: TestClient, test_user_data):
        """Test successful user registration"""
        response = client.post("/auth/register", json=test_user_data)
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == test_user_data["email"]
        assert data["username"] == test_user_data["username"]
        assert data["role"] == UserRole.USER
        assert "id" in data
        assert "created_at" in data
        assert "password" not in data  # Password should not be returned

    def test_register_user_duplicate_email(self, client: TestClient, test_user_data):
        """Test registration with duplicate email fails"""
        # Register first user
        client.post("/auth/register", json=test_user_data)
        
        # Try to register with same email
        duplicate_data = test_user_data.copy()
        duplicate_data["username"] = "different_username"
        response = client.post("/auth/register", json=duplicate_data)
        assert response.status_code == 400
        assert "email already registered" in response.json()["detail"].lower()

    def test_register_user_duplicate_username(self, client: TestClient, test_user_data):
        """Test registration with duplicate username fails"""
        # Register first user
        client.post("/auth/register", json=test_user_data)
        
        # Try to register with same username
        duplicate_data = test_user_data.copy()
        duplicate_data["email"] = "different@example.com"
        response = client.post("/auth/register", json=duplicate_data)
        assert response.status_code == 400
        assert "username already taken" in response.json()["detail"].lower()

    def test_register_user_invalid_email(self, client: TestClient, test_user_data):
        """Test registration with invalid email format"""
        invalid_data = test_user_data.copy()
        invalid_data["email"] = "invalid-email"
        response = client.post("/auth/register", json=invalid_data)
        assert response.status_code == 422

    def test_register_user_weak_password(self, client: TestClient, test_user_data):
        """Test registration with weak password"""
        weak_password_data = test_user_data.copy()
        weak_password_data["password"] = "123"
        response = client.post("/auth/register", json=weak_password_data)
        assert response.status_code == 422

class TestUserLogin:
    def test_login_success(self, client: TestClient, test_user_data):
        """Test successful user login"""
        # Register user first
        client.post("/auth/register", json=test_user_data)
        
        # Login
        login_data = {
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        }
        response = client.post("/auth/login", json=login_data)
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    def test_login_invalid_email(self, client: TestClient, test_user_data):
        """Test login with non-existent email"""
        client.post("/auth/register", json=test_user_data)
        
        login_data = {
            "email": "nonexistent@example.com",
            "password": test_user_data["password"]
        }
        response = client.post("/auth/login", json=login_data)
        assert response.status_code == 401
        assert "invalid credentials" in response.json()["detail"].lower()

    def test_login_invalid_password(self, client: TestClient, test_user_data):
        """Test login with wrong password"""
        client.post("/auth/register", json=test_user_data)
        
        login_data = {
            "email": test_user_data["email"],
            "password": "wrongpassword"
        }
        response = client.post("/auth/login", json=login_data)
        assert response.status_code == 401
        assert "invalid credentials" in response.json()["detail"].lower()

class TestTokenValidation:
    def test_protected_route_with_valid_token(self, client: TestClient, test_user_data):
        """Test accessing protected route with valid token"""
        # Register and login
        client.post("/auth/register", json=test_user_data)
        login_response = client.post("/auth/login", json={
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        })
        token = login_response.json()["access_token"]
        
        # Access protected route
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/auth/me", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == test_user_data["email"]

    def test_protected_route_without_token(self, client: TestClient):
        """Test accessing protected route without token"""
        response = client.get("/auth/me")
        assert response.status_code == 401

    def test_protected_route_with_invalid_token(self, client: TestClient):
        """Test accessing protected route with invalid token"""
        headers = {"Authorization": "Bearer invalid_token"}
        response = client.get("/auth/me", headers=headers)
        assert response.status_code == 401

class TestRoleBasedAccess:
    def test_admin_route_access_as_user(self, client: TestClient, test_user_data):
        """Test accessing admin route as regular user fails"""
        # Register and login as regular user
        client.post("/auth/register", json=test_user_data)
        login_response = client.post("/auth/login", json={
            "email": test_user_data["email"],
            "password": test_user_data["password"]
        })
        token = login_response.json()["access_token"]
        
        # Try to access admin route
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/auth/admin/users", headers=headers)
        assert response.status_code == 403

    def test_admin_route_access_as_admin(self, client: TestClient, test_user_data):
        """Test accessing admin route as admin user succeeds"""
        # Register user as admin (this would normally be done by another admin)
        admin_data = test_user_data.copy()
        admin_data["role"] = UserRole.ADMIN
        
        # For testing, we'll need to create admin user directly in database
        # This test will be updated once we implement admin creation
        pass
