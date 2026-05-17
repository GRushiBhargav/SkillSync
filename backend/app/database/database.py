# Database initialization and connection management
# This module sets up the database connection and provides a session factory for interacting with the database.
# It uses SQLAlchemy for ORM and connection pooling.
# temprary for testing we create a SQLite database in memory, but in production, this should be replaced with a persistent database like PostgreSQL or MySQL.
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

SQLALCHEMY_DATABASE_URL = "sqlite:///./backend/app/database/test_metadata.db"

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
# Test the database connection
try:
    with engine.connect() as connection:
        print("[OK] Database connection successful")
except Exception as e:
    print(f"[FAIL] Database connection failed: {e}")
