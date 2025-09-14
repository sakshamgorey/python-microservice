# Laravel to FastAPI Migration Guide

This guide helps Laravel developers understand how concepts from Laravel translate to this Python/FastAPI microservice.

## 🏗️ Framework Comparison

| Concept | Laravel | FastAPI | Notes |
|---------|---------|---------|-------|
| **Framework** | Laravel (PHP) | FastAPI (Python) | Both are modern, fast frameworks |
| **ORM** | Eloquent | SQLAlchemy | Similar active record patterns |
| **Validation** | Form Requests | Pydantic | Both provide request validation |
| **Routing** | Route::group() | APIRouter | Similar route organization |
| **Middleware** | Middleware | Dependencies | FastAPI uses dependency injection |
| **Testing** | PHPUnit | pytest | Both support TDD/BDD |

## 📁 Directory Structure Mapping

### Laravel Structure → FastAPI Structure

```
Laravel                    FastAPI
├── app/                   ├── app/
│   ├── Models/           │   ├── models.py
│   ├── Http/             │   ├── routers/
│   │   └── Controllers/  │   │   └── auth.py
│   ├── Providers/        │   ├── config.py
│   └── Services/         │   └── auth.py
├── config/               ├── app/
│   ├── app.php          │   └── config.py
│   └── database.php     │   └── database.py
├── database/             ├── alembic/
│   └── migrations/      │   └── versions/
├── routes/               ├── app/
│   └── api.php          │   └── main.py
├── tests/                ├── tests/
└── .env                  └── .env
```

## 🔧 Key Differences

### 1. Request/Response Handling

**Laravel:**
```php
// app/Http/Controllers/AuthController.php
class AuthController extends Controller
{
    public function register(RegisterRequest $request)
    {
        $user = User::create($request->validated());
        return response()->json($user, 201);
    }
}
```

**FastAPI:**
```python
# app/routers/auth.py
@router.post("/register", response_model=UserResponse, status_code=201)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    user = create_user(db, user_data)
    return user
```

### 2. Model Definitions

**Laravel (Eloquent):**
```php
// app/Models/User.php
class User extends Model
{
    protected $fillable = ['email', 'username', 'password'];
    
    protected $hidden = ['password'];
    
    protected $casts = [
        'email_verified_at' => 'datetime',
    ];
}
```

**FastAPI (SQLAlchemy):**
```python
# app/models.py
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
```

### 3. Validation

**Laravel (Form Requests):**
```php
// app/Http/Requests/RegisterRequest.php
class RegisterRequest extends FormRequest
{
    public function rules()
    {
        return [
            'email' => 'required|email|unique:users',
            'username' => 'required|string|unique:users',
            'password' => 'required|string|min:8',
        ];
    }
}
```

**FastAPI (Pydantic):**
```python
# app/schemas.py
class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        return v
```

### 4. Authentication

**Laravel (Sanctum/Passport):**
```php
// Using Laravel Sanctum
Route::middleware('auth:sanctum')->group(function () {
    Route::get('/user', function (Request $request) {
        return $request->user();
    });
});
```

**FastAPI (JWT):**
```python
# app/routers/auth.py
@router.get("/me", response_model=UserResponse)
async def get_current_user(
    current_user: User = Depends(get_current_user)
):
    return current_user
```

### 5. Database Migrations

**Laravel:**
```php
// database/migrations/create_users_table.php
Schema::create('users', function (Blueprint $table) {
    $table->id();
    $table->string('email')->unique();
    $table->string('username')->unique();
    $table->string('password');
    $table->timestamps();
});
```

**FastAPI (Alembic):**
```python
# alembic/versions/001_create_users.py
def upgrade():
    op.create_table('users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(), nullable=False),
        sa.Column('username', sa.String(), nullable=False),
        sa.Column('hashed_password', sa.String(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
```

## 🧪 Testing Differences

### Laravel Testing
```php
// tests/Feature/AuthTest.php
public function test_user_can_register()
{
    $response = $this->postJson('/api/register', [
        'email' => 'test@example.com',
        'username' => 'testuser',
        'password' => 'password123'
    ]);
    
    $response->assertStatus(201);
    $this->assertDatabaseHas('users', ['email' => 'test@example.com']);
}
```

### FastAPI Testing
```python
# tests/test_auth.py
def test_register_user_success(client: TestClient, test_user_data):
    response = client.post("/auth/register", json=test_user_data)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == test_user_data["email"]
```

## 🔄 Common Patterns

### 1. Service Layer Pattern

**Laravel:**
```php
// app/Services/AuthService.php
class AuthService
{
    public function register(array $data): User
    {
        $data['password'] = Hash::make($data['password']);
        return User::create($data);
    }
}
```

**FastAPI:**
```python
# app/auth.py
def create_user(db: Session, user: UserCreate) -> User:
    hashed_password = get_password_hash(user.password)
    db_user = User(
        email=user.email,
        username=user.username,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user
```

### 2. Middleware/Dependencies

**Laravel:**
```php
// app/Http/Middleware/AdminMiddleware.php
class AdminMiddleware
{
    public function handle($request, Closure $next)
    {
        if (!auth()->user()->isAdmin()) {
            abort(403);
        }
        return $next($request);
    }
}
```

**FastAPI:**
```python
# app/auth.py
def get_current_admin_user(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    return current_user
```

## 🚀 Getting Started Tips

1. **Start with Models**: Define your database models first (like Laravel migrations)
2. **Use Pydantic**: Leverage Pydantic for validation (similar to Form Requests)
3. **Dependency Injection**: FastAPI's dependency system is powerful (like Laravel's service container)
4. **Async Support**: FastAPI supports async/await out of the box
5. **Auto Documentation**: FastAPI generates OpenAPI docs automatically

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Pydantic Documentation](https://pydantic-docs.helpmanual.io/)
- [pytest Documentation](https://docs.pytest.org/)
