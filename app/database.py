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
