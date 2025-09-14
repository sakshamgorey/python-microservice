# Database Models Guide

This document explains the database models and their Laravel equivalents.

## 📊 Model Overview

Our authentication microservice uses SQLAlchemy ORM, which is similar to Laravel's Eloquent ORM but with some key differences.

## 🏗️ User Model

### File: `app/models.py`

```python
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
import enum

Base = declarative_base()

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    USER = "user"
    MODERATOR = "moderator"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    role = Column(Enum(UserRole), default=UserRole.USER)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
```

### Laravel Equivalent

```php
// app/Models/User.php
class User extends Model
{
    protected $fillable = [
        'email', 'username', 'password', 'is_active', 'role'
    ];
    
    protected $hidden = ['password'];
    
    protected $casts = [
        'is_active' => 'boolean',
        'role' => 'string',
        'created_at' => 'datetime',
        'updated_at' => 'datetime',
    ];
    
    const ROLE_ADMIN = 'admin';
    const ROLE_USER = 'user';
    const ROLE_MODERATOR = 'moderator';
}
```

## 🔍 Key Differences

### 1. Model Definition

| Aspect | Laravel Eloquent | SQLAlchemy |
|--------|------------------|------------|
| **Base Class** | `extends Model` | `Base = declarative_base()` |
| **Table Name** | `protected $table = 'users'` | `__tablename__ = "users"` |
| **Primary Key** | Auto-detected `id` | `Column(Integer, primary_key=True)` |
| **Timestamps** | `$timestamps = true` | Manual `created_at`, `updated_at` |

### 2. Column Definitions

**Laravel Migration:**
```php
Schema::create('users', function (Blueprint $table) {
    $table->id();
    $table->string('email')->unique();
    $table->string('username')->unique();
    $table->string('password');
    $table->boolean('is_active')->default(true);
    $table->enum('role', ['admin', 'user', 'moderator'])->default('user');
    $table->timestamps();
});
```

**SQLAlchemy Model:**
```python
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    role = Column(Enum(UserRole), default=UserRole.USER)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
```

### 3. Relationships

**Laravel (One-to-Many):**
```php
// User model
public function posts()
{
    return $this->hasMany(Post::class);
}

// Post model
public function user()
{
    return $this->belongsTo(User::class);
}
```

**SQLAlchemy (One-to-Many):**
```python
# User model
from sqlalchemy.orm import relationship

class User(Base):
    # ... other columns
    posts = relationship("Post", back_populates="user")

class Post(Base):
    __tablename__ = "posts"
    
    id = Column(Integer, primary_key=True)
    title = Column(String)
    user_id = Column(Integer, ForeignKey("users.id"))
    user = relationship("User", back_populates="posts")
```

## 🗄️ Database Connection

### File: `app/database.py`

```python
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.config import settings

def get_database_url():
    return settings.DATABASE_URL

engine = create_engine(get_database_url())
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

### Laravel Equivalent

```php
// config/database.php
return [
    'default' => env('DB_CONNECTION', 'mysql'),
    'connections' => [
        'mysql' => [
            'driver' => 'mysql',
            'host' => env('DB_HOST', '127.0.0.1'),
            'database' => env('DB_DATABASE', 'forge'),
            'username' => env('DB_USERNAME', 'forge'),
            'password' => env('DB_PASSWORD', ''),
        ],
    ],
];
```

## 🔄 CRUD Operations

### Creating Records

**Laravel:**
```php
$user = User::create([
    'email' => 'test@example.com',
    'username' => 'testuser',
    'password' => Hash::make('password123')
]);
```

**SQLAlchemy:**
```python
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

### Reading Records

**Laravel:**
```php
// Find by ID
$user = User::find(1);

// Find by email
$user = User::where('email', 'test@example.com')->first();

// Get all users
$users = User::all();
```

**SQLAlchemy:**
```python
# Find by ID
user = db.query(User).filter(User.id == user_id).first()

# Find by email
user = db.query(User).filter(User.email == email).first()

# Get all users
users = db.query(User).all()
```

### Updating Records

**Laravel:**
```php
$user = User::find(1);
$user->update(['is_active' => false]);

// Or
User::where('id', 1)->update(['is_active' => false]);
```

**SQLAlchemy:**
```python
user = db.query(User).filter(User.id == user_id).first()
user.is_active = False
db.commit()
```

### Deleting Records

**Laravel:**
```php
$user = User::find(1);
$user->delete();

// Or
User::destroy(1);
```

**SQLAlchemy:**
```python
user = db.query(User).filter(User.id == user_id).first()
db.delete(user)
db.commit()
```

## 🚀 Migrations

### Laravel Migrations
```bash
# Create migration
php artisan make:migration create_users_table

# Run migrations
php artisan migrate

# Rollback
php artisan migrate:rollback
```

### SQLAlchemy (Alembic) Migrations
```bash
# Create migration
alembic revision --autogenerate -m "create users table"

# Run migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## 🔐 Security Considerations

### Password Hashing

**Laravel:**
```php
use Illuminate\Support\Facades\Hash;

$hashedPassword = Hash::make($password);
$isValid = Hash::check($password, $hashedPassword);
```

**SQLAlchemy:**
```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)
```

## 📝 Best Practices

1. **Always use transactions** for multiple database operations
2. **Hash passwords** before storing in database
3. **Use indexes** on frequently queried columns
4. **Validate data** before database operations
5. **Use proper foreign key constraints** for relationships
6. **Handle database errors** gracefully
7. **Use connection pooling** in production

## 🧪 Testing Database Operations

### Laravel Testing
```php
public function test_user_creation()
{
    $user = User::factory()->create();
    $this->assertDatabaseHas('users', ['id' => $user->id]);
}
```

### SQLAlchemy Testing
```python
def test_create_user(db_session):
    user = User(email="test@example.com", username="testuser")
    db_session.add(user)
    db_session.commit()
    
    assert user.id is not None
    assert user.email == "test@example.com"
```
