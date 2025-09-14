# API Endpoints Documentation

This document provides comprehensive API documentation with Laravel equivalents for each endpoint.

## 🌐 Base URL

```
Development: http://localhost:8000
Production: https://your-domain.com
```

## 🔐 Authentication Endpoints

### 1. User Registration

**Endpoint:** `POST /auth/register`

**Description:** Register a new user account

**Request Body:**
```json
{
  "email": "user@example.com",
  "username": "username",
  "password": "password123"
}
```

**Response (201 Created):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "is_active": true,
  "role": "user",
  "created_at": "2024-01-01T00:00:00Z"
}
```

**Error Responses:**
- `400 Bad Request`: Email already registered or username taken
- `422 Unprocessable Entity`: Validation errors

**Laravel Equivalent:**
```php
// routes/api.php
Route::post('/register', [AuthController::class, 'register']);

// app/Http/Controllers/AuthController.php
public function register(RegisterRequest $request)
{
    $user = User::create([
        'email' => $request->email,
        'username' => $request->username,
        'password' => Hash::make($request->password),
    ]);
    
    return response()->json($user, 201);
}
```

### 2. User Login

**Endpoint:** `POST /auth/login`

**Description:** Authenticate user and return JWT tokens

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer"
}
```

**Error Responses:**
- `401 Unauthorized`: Invalid credentials
- `422 Unprocessable Entity`: Validation errors

**Laravel Equivalent:**
```php
// routes/api.php
Route::post('/login', [AuthController::class, 'login']);

// app/Http/Controllers/AuthController.php
public function login(LoginRequest $request)
{
    if (!Auth::attempt($request->only('email', 'password'))) {
        return response()->json(['message' => 'Invalid credentials'], 401);
    }
    
    $user = Auth::user();
    $token = $user->createToken('auth-token')->plainTextToken;
    
    return response()->json([
        'access_token' => $token,
        'token_type' => 'bearer'
    ]);
}
```

### 3. Get Current User

**Endpoint:** `GET /auth/me`

**Description:** Get current authenticated user information

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "is_active": true,
  "role": "user",
  "created_at": "2024-01-01T00:00:00Z"
}
```

**Error Responses:**
- `401 Unauthorized`: Invalid or missing token

**Laravel Equivalent:**
```php
// routes/api.php
Route::middleware('auth:sanctum')->group(function () {
    Route::get('/user', function (Request $request) {
        return $request->user();
    });
});
```

### 4. Refresh Token

**Endpoint:** `POST /auth/refresh`

**Description:** Refresh access token using refresh token

**Request Body:**
```json
{
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer"
}
```

**Error Responses:**
- `401 Unauthorized`: Invalid refresh token

**Laravel Equivalent:**
```php
// routes/api.php
Route::middleware('auth:sanctum')->group(function () {
    Route::post('/refresh', [AuthController::class, 'refresh']);
});

// app/Http/Controllers/AuthController.php
public function refresh(Request $request)
{
    $user = $request->user();
    $user->tokens()->delete(); // Revoke old tokens
    
    $token = $user->createToken('auth-token')->plainTextToken;
    
    return response()->json([
        'access_token' => $token,
        'token_type' => 'bearer'
    ]);
}
```

### 5. Logout

**Endpoint:** `POST /auth/logout`

**Description:** Logout user and invalidate tokens

**Headers:**
```
Authorization: Bearer <access_token>
```

**Response (200 OK):**
```json
{
  "message": "Successfully logged out"
}
```

**Laravel Equivalent:**
```php
// routes/api.php
Route::middleware('auth:sanctum')->group(function () {
    Route::post('/logout', [AuthController::class, 'logout']);
});

// app/Http/Controllers/AuthController.php
public function logout(Request $request)
{
    $request->user()->currentAccessToken()->delete();
    
    return response()->json(['message' => 'Successfully logged out']);
}
```

## 👥 User Management Endpoints (Admin Only)

### 6. Get All Users

**Endpoint:** `GET /auth/admin/users`

**Description:** Get list of all users (Admin only)

**Headers:**
```
Authorization: Bearer <admin_access_token>
```

**Query Parameters:**
- `page` (optional): Page number for pagination
- `limit` (optional): Number of users per page
- `search` (optional): Search by email or username

**Response (200 OK):**
```json
{
  "users": [
    {
      "id": 1,
      "email": "user@example.com",
      "username": "username",
      "is_active": true,
      "role": "user",
      "created_at": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 1,
  "page": 1,
  "limit": 10
}
```

**Error Responses:**
- `401 Unauthorized`: Invalid or missing token
- `403 Forbidden`: Insufficient permissions

**Laravel Equivalent:**
```php
// routes/api.php
Route::middleware(['auth:sanctum', 'can:admin'])->group(function () {
    Route::get('/admin/users', [AdminController::class, 'users']);
});

// app/Http/Controllers/AdminController.php
public function users(Request $request)
{
    $query = User::query();
    
    if ($request->has('search')) {
        $query->where(function($q) use ($request) {
            $q->where('email', 'like', '%' . $request->search . '%')
              ->orWhere('username', 'like', '%' . $request->search . '%');
        });
    }
    
    $users = $query->paginate($request->get('limit', 10));
    
    return response()->json($users);
}
```

### 7. Get User by ID

**Endpoint:** `GET /auth/admin/users/{user_id}`

**Description:** Get specific user by ID (Admin only)

**Headers:**
```
Authorization: Bearer <admin_access_token>
```

**Response (200 OK):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "is_active": true,
  "role": "user",
  "created_at": "2024-01-01T00:00:00Z"
}
```

**Error Responses:**
- `401 Unauthorized`: Invalid or missing token
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: User not found

### 8. Update User

**Endpoint:** `PUT /auth/admin/users/{user_id}`

**Description:** Update user information (Admin only)

**Headers:**
```
Authorization: Bearer <admin_access_token>
```

**Request Body:**
```json
{
  "email": "newemail@example.com",
  "username": "newusername",
  "is_active": false,
  "role": "moderator"
}
```

**Response (200 OK):**
```json
{
  "id": 1,
  "email": "newemail@example.com",
  "username": "newusername",
  "is_active": false,
  "role": "moderator",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T01:00:00Z"
}
```

**Laravel Equivalent:**
```php
// routes/api.php
Route::middleware(['auth:sanctum', 'can:admin'])->group(function () {
    Route::put('/admin/users/{user}', [AdminController::class, 'updateUser']);
});

// app/Http/Controllers/AdminController.php
public function updateUser(UpdateUserRequest $request, User $user)
{
    $user->update($request->validated());
    
    return response()->json($user);
}
```

### 9. Delete User

**Endpoint:** `DELETE /auth/admin/users/{user_id}`

**Description:** Delete user account (Admin only)

**Headers:**
```
Authorization: Bearer <admin_access_token>
```

**Response (200 OK):**
```json
{
  "message": "User deleted successfully"
}
```

**Error Responses:**
- `401 Unauthorized`: Invalid or missing token
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: User not found

## 🔒 Role Management Endpoints

### 10. Change User Role

**Endpoint:** `POST /auth/admin/users/{user_id}/role`

**Description:** Change user role (Admin only)

**Headers:**
```
Authorization: Bearer <admin_access_token>
```

**Request Body:**
```json
{
  "role": "moderator"
}
```

**Response (200 OK):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "username",
  "is_active": true,
  "role": "moderator",
  "created_at": "2024-01-01T00:00:00Z"
}
```

## 📊 Health Check Endpoints

### 11. Health Check

**Endpoint:** `GET /health`

**Description:** Check service health status

**Response (200 OK):**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T00:00:00Z",
  "version": "1.0.0",
  "database": "connected"
}
```

## 🔧 Error Response Format

All error responses follow this format:

```json
{
  "detail": "Error message description",
  "error_code": "ERROR_CODE",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

## 📝 Common HTTP Status Codes

| Status Code | Description | Usage |
|-------------|-------------|-------|
| `200 OK` | Request successful | GET, PUT, POST (non-creation) |
| `201 Created` | Resource created | POST (creation) |
| `400 Bad Request` | Invalid request data | Validation errors |
| `401 Unauthorized` | Authentication required | Missing/invalid token |
| `403 Forbidden` | Insufficient permissions | Role-based access |
| `404 Not Found` | Resource not found | Invalid ID |
| `422 Unprocessable Entity` | Validation errors | Invalid input format |
| `500 Internal Server Error` | Server error | Unexpected errors |

## 🔐 Authentication Headers

All protected endpoints require the following header:

```
Authorization: Bearer <access_token>
```

## 📋 Request/Response Examples

### Complete Registration Flow

```bash
# 1. Register user
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "password123"
  }'

# 2. Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123"
  }'

# 3. Access protected route
curl -X GET http://localhost:8000/auth/me \
  -H "Authorization: Bearer <access_token>"
```

### Laravel Equivalent

```bash
# 1. Register user
curl -X POST http://localhost:8000/api/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "password123"
  }'

# 2. Login
curl -X POST http://localhost:8000/api/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123"
  }'

# 3. Access protected route
curl -X GET http://localhost:8000/api/user \
  -H "Authorization: Bearer <access_token>"
```

## 🚀 Rate Limiting

All endpoints are rate-limited to prevent abuse:

- **Authentication endpoints**: 5 requests per minute per IP
- **Protected endpoints**: 100 requests per minute per user
- **Admin endpoints**: 50 requests per minute per admin

## 📚 Interactive Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

These provide interactive API documentation where you can test endpoints directly.
