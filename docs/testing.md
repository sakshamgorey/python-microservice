# Testing Guide

This document explains the testing approach and how it compares to Laravel's testing patterns.

## 🧪 Testing Overview

Our microservice uses pytest for testing, which is similar to Laravel's PHPUnit but with some key differences in syntax and approach.

## 🏗️ Test Structure

### Test Directory Structure

```
tests/
├── __init__.py              # Python package marker
├── conftest.py              # Test configuration and fixtures
├── test_auth.py             # Authentication tests
├── test_models.py           # Model tests
└── test_routes.py           # Route tests
```

### Laravel Equivalent

```
tests/
├── Feature/
│   ├── AuthTest.php         # Feature tests
│   └── UserTest.php
├── Unit/
│   ├── UserTest.php         # Unit tests
│   └── AuthServiceTest.php
└── TestCase.php             # Base test class
```

## 🔧 Test Configuration

### File: `tests/conftest.py`

```python
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app, get_db
from app.models import Base
from app.database import get_database_url

# Create test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

@pytest.fixture(scope="function")
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client(db_session):
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture
def test_user_data():
    return {
        "email": "test@example.com",
        "username": "testuser",
        "password": "testpassword123"
    }
```

### Laravel Equivalent

```php
// tests/TestCase.php
<?php

namespace Tests;

use Illuminate\Foundation\Testing\TestCase as BaseTestCase;

abstract class TestCase extends BaseTestCase
{
    use CreatesApplication;
    
    protected function setUp(): void
    {
        parent::setUp();
        $this->artisan('migrate:fresh');
    }
}

// tests/Feature/AuthTest.php
<?php

namespace Tests\Feature;

use Tests\TestCase;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;

class AuthTest extends TestCase
{
    use RefreshDatabase;
    
    protected function setUp(): void
    {
        parent::setUp();
    }
}
```

## 🧪 Test Types

### 1. Unit Tests

**FastAPI Unit Test:**
```python
# tests/test_models.py
import pytest
from app.models import User, UserRole
from app.auth import get_password_hash, verify_password

def test_user_creation():
    """Test user model creation"""
    user = User(
        email="test@example.com",
        username="testuser",
        hashed_password=get_password_hash("password123")
    )
    
    assert user.email == "test@example.com"
    assert user.username == "testuser"
    assert user.role == UserRole.USER
    assert user.is_active == True

def test_password_hashing():
    """Test password hashing and verification"""
    password = "testpassword123"
    hashed = get_password_hash(password)
    
    assert hashed != password
    assert verify_password(password, hashed) == True
    assert verify_password("wrongpassword", hashed) == False
```

**Laravel Unit Test:**
```php
// tests/Unit/UserTest.php
<?php

namespace Tests\Unit;

use Tests\TestCase;
use App\Models\User;
use Illuminate\Foundation\Testing\RefreshDatabase;

class UserTest extends TestCase
{
    use RefreshDatabase;
    
    public function test_user_creation()
    {
        $user = User::factory()->create([
            'email' => 'test@example.com',
            'username' => 'testuser'
        ]);
        
        $this->assertEquals('test@example.com', $user->email);
        $this->assertEquals('testuser', $user->username);
        $this->assertEquals('user', $user->role);
    }
    
    public function test_password_hashing()
    {
        $password = 'testpassword123';
        $user = User::factory()->create(['password' => $password]);
        
        $this->assertNotEquals($password, $user->password);
        $this->assertTrue(Hash::check($password, $user->password));
    }
}
```

### 2. Integration Tests

**FastAPI Integration Test:**
```python
# tests/test_auth.py
def test_user_registration_flow(client: TestClient, test_user_data):
    """Test complete user registration flow"""
    # Test registration
    response = client.post("/auth/register", json=test_user_data)
    assert response.status_code == 201
    
    data = response.json()
    assert data["email"] == test_user_data["email"]
    assert data["username"] == test_user_data["username"]
    assert "password" not in data  # Password should not be returned
    
    # Test login with registered user
    login_data = {
        "email": test_user_data["email"],
        "password": test_user_data["password"]
    }
    login_response = client.post("/auth/login", json=login_data)
    assert login_response.status_code == 200
    
    token_data = login_response.json()
    assert "access_token" in token_data
    assert "refresh_token" in token_data
```

**Laravel Integration Test:**
```php
// tests/Feature/AuthTest.php
public function test_user_registration_flow()
{
    $userData = [
        'email' => 'test@example.com',
        'username' => 'testuser',
        'password' => 'password123'
    ];
    
    // Test registration
    $response = $this->postJson('/api/register', $userData);
    $response->assertStatus(201);
    $response->assertJson([
        'email' => 'test@example.com',
        'username' => 'testuser'
    ]);
    $response->assertJsonMissing(['password']);
    
    // Test login
    $loginResponse = $this->postJson('/api/login', [
        'email' => 'test@example.com',
        'password' => 'password123'
    ]);
    $loginResponse->assertStatus(200);
    $loginResponse->assertJsonStructure(['token']);
}
```

### 3. API Tests

**FastAPI API Test:**
```python
def test_protected_route_access(client: TestClient, test_user_data):
    """Test accessing protected routes"""
    # Register and login
    client.post("/auth/register", json=test_user_data)
    login_response = client.post("/auth/login", json={
        "email": test_user_data["email"],
        "password": test_user_data["password"]
    })
    token = login_response.json()["access_token"]
    
    # Test protected route with valid token
    headers = {"Authorization": f"Bearer {token}"}
    response = client.get("/auth/me", headers=headers)
    assert response.status_code == 200
    
    # Test protected route without token
    response = client.get("/auth/me")
    assert response.status_code == 401
    
    # Test protected route with invalid token
    headers = {"Authorization": "Bearer invalid_token"}
    response = client.get("/auth/me", headers=headers)
    assert response.status_code == 401
```

**Laravel API Test:**
```php
public function test_protected_route_access()
{
    $user = User::factory()->create();
    $token = $user->createToken('test-token')->plainTextToken;
    
    // Test with valid token
    $response = $this->withHeaders([
        'Authorization' => 'Bearer ' . $token,
    ])->getJson('/api/user');
    $response->assertStatus(200);
    
    // Test without token
    $response = $this->getJson('/api/user');
    $response->assertStatus(401);
    
    // Test with invalid token
    $response = $this->withHeaders([
        'Authorization' => 'Bearer invalid-token',
    ])->getJson('/api/user');
    $response->assertStatus(401);
}
```

## 🔧 Test Fixtures

### FastAPI Fixtures

```python
# tests/conftest.py
@pytest.fixture
def admin_user_data():
    return {
        "email": "admin@example.com",
        "username": "admin",
        "password": "adminpassword123",
        "role": UserRole.ADMIN
    }

@pytest.fixture
def authenticated_user(client: TestClient, test_user_data):
    """Create and authenticate a user"""
    client.post("/auth/register", json=test_user_data)
    login_response = client.post("/auth/login", json={
        "email": test_user_data["email"],
        "password": test_user_data["password"]
    })
    token = login_response.json()["access_token"]
    return {
        "user_data": test_user_data,
        "token": token,
        "headers": {"Authorization": f"Bearer {token}"}
    }

@pytest.fixture
def admin_user(client: TestClient, admin_user_data):
    """Create and authenticate an admin user"""
    # This would require admin creation endpoint
    pass
```

### Laravel Factories

```php
// database/factories/UserFactory.php
<?php

namespace Database\Factories;

use App\Models\User;
use Illuminate\Database\Eloquent\Factories\Factory;
use Illuminate\Support\Str;

class UserFactory extends Factory
{
    protected $model = User::class;
    
    public function definition()
    {
        return [
            'email' => $this->faker->unique()->safeEmail(),
            'username' => $this->faker->unique()->userName(),
            'password' => Hash::make('password'),
            'role' => 'user',
            'is_active' => true,
        ];
    }
    
    public function admin()
    {
        return $this->state(function (array $attributes) {
            return [
                'role' => 'admin',
            ];
        });
    }
}

// In tests
$user = User::factory()->create();
$admin = User::factory()->admin()->create();
```

## 🚀 Running Tests

### FastAPI (pytest)

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_auth.py

# Run with coverage
pytest --cov=app

# Run specific test
pytest tests/test_auth.py::TestUserRegistration::test_register_user_success

# Run tests matching pattern
pytest -k "test_register"

# Run with parallel execution
pytest -n auto
```

### Laravel (PHPUnit)

```bash
# Run all tests
php artisan test

# Run specific test file
php artisan test tests/Feature/AuthTest.php

# Run specific test method
php artisan test --filter test_user_registration

# Run with coverage
php artisan test --coverage

# Run with verbose output
php artisan test -v
```

## 📊 Test Coverage

### FastAPI Coverage

```bash
# Install coverage
pip install pytest-cov

# Run with coverage
pytest --cov=app --cov-report=html

# Coverage report will be in htmlcov/index.html
```

### Laravel Coverage

```bash
# Install Xdebug
# Run with coverage
php artisan test --coverage

# Or use PHPUnit directly
./vendor/bin/phpunit --coverage-html coverage
```

## 🧪 Test Data Management

### FastAPI Test Database

```python
# tests/conftest.py
@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database for each test"""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)  # Clean up after each test
```

### Laravel Test Database

```php
// tests/TestCase.php
use Illuminate\Foundation\Testing\RefreshDatabase;

class TestCase extends BaseTestCase
{
    use RefreshDatabase;  // Automatically migrates and cleans database
}
```

## 🔧 Mocking and Stubbing

### FastAPI Mocking

```python
from unittest.mock import patch, MagicMock

def test_external_api_call(client: TestClient):
    """Test with mocked external API"""
    with patch('app.services.external_api') as mock_api:
        mock_api.return_value = {"status": "success"}
        
        response = client.get("/api/external-data")
        assert response.status_code == 200
        assert response.json()["status"] == "success"
```

### Laravel Mocking

```php
use Mockery;

public function test_external_api_call()
{
    $mock = Mockery::mock(ExternalApiService::class);
    $mock->shouldReceive('getData')
         ->once()
         ->andReturn(['status' => 'success']);
    
    $this->app->instance(ExternalApiService::class, $mock);
    
    $response = $this->getJson('/api/external-data');
    $response->assertStatus(200);
    $response->assertJson(['status' => 'success']);
}
```

## 📝 Best Practices

1. **Test Isolation**: Each test should be independent
2. **Descriptive Names**: Use clear, descriptive test names
3. **Arrange-Act-Assert**: Structure tests clearly
4. **Mock External Dependencies**: Don't rely on external services
5. **Test Edge Cases**: Include boundary conditions and error cases
6. **Keep Tests Fast**: Use in-memory databases for unit tests
7. **Test Coverage**: Aim for high coverage but focus on critical paths
8. **Clean Up**: Always clean up test data
9. **Use Fixtures**: Reuse common test data
10. **Document Complex Tests**: Add comments for complex test logic
