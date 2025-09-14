# 🚀 Startup Guide - User Authentication Microservice

This guide will help you get the User Authentication & Authorization Microservice up and running quickly.

## 📋 Prerequisites

- **Python 3.8+** (Python 3.9.6+ recommended)
- **Git** (for cloning the repository)
- **Docker** (optional, for containerized deployment)

## 🏃‍♂️ Quick Start (Local Development)

### Step 1: Clone and Navigate
```bash
git clone <your-repository-url>
cd microservice
```

### Step 2: Create Virtual Environment
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Set Up Environment Variables
```bash
# Copy environment template
cp env.example .env

# Edit .env file with your settings
# For development, you can use the default SQLite database
```

### Step 5: Run Tests (TDD Verification)
```bash
# Run all tests to verify everything works
python -m pytest tests/ -v

# Expected output: 13 passed tests
```

### Step 6: Start the Application
```bash
# Start the development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Step 7: Verify Installation
Open your browser and visit:
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Root Endpoint**: http://localhost:8000/

## 🐳 Docker Setup (Alternative)

### Option 1: Docker Compose (Recommended)
```bash
# Start all services (app + database)
docker-compose up --build

# Run in background
docker-compose up -d --build
```

### Option 2: Docker Only
```bash
# Build the image
docker build -t auth-service .

# Run the container
docker run -p 8000:8000 --env-file .env auth-service
```

## 🧪 Testing the API

### 1. User Registration
```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "password123"
  }'
```

### 2. User Login
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123"
  }'
```

### 3. Access Protected Route
```bash
# Use the access_token from login response
curl -X GET "http://localhost:8000/auth/me" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## 📊 Interactive API Testing

### Swagger UI
Visit http://localhost:8000/docs for interactive API documentation where you can:
- Test all endpoints directly
- See request/response schemas
- Try authentication flows

### ReDoc
Visit http://localhost:8000/redoc for alternative API documentation.

## 🔧 Configuration Options

### Environment Variables (.env file)
```env
# Database Configuration
DATABASE_URL=sqlite:///./auth_service.db  # SQLite for development
# DATABASE_URL=postgresql://user:pass@localhost:5432/auth_service  # PostgreSQL for production

# JWT Configuration
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
```

### Database Options
- **SQLite** (default): File-based, perfect for development
- **PostgreSQL**: Recommended for production
- **MySQL**: Also supported

## 🚀 Production Deployment

### 1. Environment Setup
```bash
# Set production environment variables
export DATABASE_URL="postgresql://user:pass@your-db-host:5432/auth_service"
export SECRET_KEY="your-very-secure-secret-key"
```

### 2. Database Migration
```bash
# If using Alembic migrations (future enhancement)
alembic upgrade head
```

### 3. Run with Production Settings
```bash
# Production server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 4. Docker Production
```bash
# Build production image
docker build -t auth-service:latest .

# Run with production environment
docker run -d \
  --name auth-service \
  -p 8000:8000 \
  --env-file .env.production \
  auth-service:latest
```

## 🧪 Running Tests

### All Tests
```bash
python -m pytest tests/ -v
```

### Specific Test File
```bash
python -m pytest tests/test_auth.py -v
```

### With Coverage
```bash
pip install pytest-cov
python -m pytest tests/ --cov=app --cov-report=html
```

### Test Categories
```bash
# Run only registration tests
python -m pytest tests/test_auth.py::TestUserRegistration -v

# Run only login tests
python -m pytest tests/test_auth.py::TestUserLogin -v
```

## 🔍 Troubleshooting

### Common Issues

#### 1. Import Errors
```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

#### 2. Database Connection Issues
```bash
# Check if database file exists (SQLite)
ls -la *.db

# For PostgreSQL, ensure service is running
# sudo service postgresql start
```

#### 3. Port Already in Use
```bash
# Find process using port 8000
lsof -i :8000

# Kill the process
kill -9 <PID>

# Or use a different port
uvicorn app.main:app --reload --port 8001
```

#### 4. Permission Issues (Docker)
```bash
# Fix Docker permissions
sudo chown -R $USER:$USER .
```

### Logs and Debugging

#### Application Logs
```bash
# Run with debug logging
uvicorn app.main:app --reload --log-level debug
```

#### Docker Logs
```bash
# View container logs
docker-compose logs -f app

# View specific service logs
docker-compose logs -f db
```

## 📚 Next Steps

### 1. Explore the Code
- Check out `app/models.py` for database models
- Review `app/routers/auth.py` for API endpoints
- Examine `tests/test_auth.py` for test examples

### 2. Read Documentation
- [Laravel to FastAPI Guide](docs/laravel-to-fastapi.md)
- [Database Models Guide](docs/database-models.md)
- [Authentication System](docs/authentication.md)
- [API Endpoints](docs/api-endpoints.md)

### 3. Extend the Service
- Add new user roles
- Implement password reset
- Add OAuth2 integration
- Create admin dashboard

### 4. Production Considerations
- Set up monitoring and logging
- Configure load balancing
- Implement rate limiting
- Set up CI/CD pipeline

## 🆘 Getting Help

### Documentation
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Pydantic Documentation](https://pydantic-docs.helpmanual.io/)

### Project Structure
```
microservice/
├── app/                    # Main application code
├── tests/                  # Test files
├── docs/                   # Documentation
├── requirements.txt        # Python dependencies
├── Dockerfile             # Docker configuration
├── docker-compose.yml     # Docker services
└── README.md              # Project overview
```

## ✅ Verification Checklist

- [ ] Virtual environment created and activated
- [ ] Dependencies installed successfully
- [ ] All tests passing (13/13)
- [ ] Application starts without errors
- [ ] API documentation accessible at /docs
- [ ] Health check endpoint responding
- [ ] Can register a new user
- [ ] Can login and get JWT token
- [ ] Can access protected routes with token

## 🎉 Success!

If you've completed all the steps above, your User Authentication & Authorization Microservice is now running successfully! 

You can now:
- Register new users
- Authenticate users with JWT tokens
- Access protected routes
- Manage users with admin privileges
- Use the interactive API documentation

Happy coding! 🚀
