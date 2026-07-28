"""
Database Configuration Module
==============================
Sets up SQLAlchemy engine, session factory, and base model class.
Connects to PostgreSQL using credentials from environment variables.

How it works:
- Reads DB credentials from .env via os.getenv()
- Creates a SQLAlchemy engine (connection pool to PostgreSQL)
- SessionLocal is a factory that creates new database sessions
- Base is the declarative base class all models inherit from
- get_db() is a dependency injector that provides a session per request
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Build the PostgreSQL connection URL from environment variables
DATABASE_URL = (
    f"postgresql://{os.getenv('DATABASE_USER', 'postgres')}:"
    f"{os.getenv('DATABASE_PASSWORD', 'password')}@"
    f"{os.getenv('DATABASE_HOST', 'localhost')}:"
    f"{os.getenv('DATABASE_PORT', '5432')}/"
    f"{os.getenv('DATABASE_NAME', 'qms_complaints')}"
)

# Create the SQLAlchemy engine - this manages the connection pool
engine = create_engine(DATABASE_URL, echo=False)

# SessionLocal is a factory for creating database sessions
# Each session represents a "workspace" for database operations
# autocommit=False means we manually control transactions
# autoflush=False means we manually flush changes to the DB
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all SQLAlchemy models (ORM classes)
Base = declarative_base()


def get_db():
    """
    Dependency function that provides a database session.
    Used with FastAPI's Depends() to inject a session into route handlers.
    
    The 'yield' makes this a generator - FastAPI handles:
    1. Creating the session (before yield)
    2. Providing it to the route handler (at yield)
    3. Closing it after the request completes (after yield in finally)
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
