"""
Database configuration and session management

Phase 2: Multi-clinic support with one database per clinic.
Each clinic has an isolated database instance for security and HIPAA compliance.
"""
from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
import os
from typing import Dict, Optional
from dotenv import load_dotenv

load_dotenv()

# Create base class for models
Base = declarative_base()

# Metadata for table creation
metadata = MetaData()

# Global storage for per-clinic engines and session makers
_clinic_engines: Dict[str, any] = {}
_clinic_session_makers: Dict[str, sessionmaker] = {}


def create_engine_for_clinic(database_url: str):
    """
    Create a SQLAlchemy engine for a specific database URL.
    
    Args:
        database_url: The database connection URL
        
    Returns:
        SQLAlchemy engine instance
    """
    if database_url.startswith("sqlite"):
        return create_engine(
            database_url,
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
    else:
        return create_engine(database_url)


def get_engine(clinic_id: str = "default_clinic"):
    """
    Get or create a database engine for a specific clinic.
    
    Args:
        clinic_id: The clinic identifier
        
    Returns:
        SQLAlchemy engine for the clinic
    """
    if clinic_id in _clinic_engines:
        return _clinic_engines[clinic_id]
    
    # Import here to avoid circular dependency
    from app.clinic_config import get_clinic_config
    
    clinic_config = get_clinic_config()
    database_url = clinic_config.get_database_url(clinic_id)
    
    if database_url is None:
        raise ValueError(f"No database configuration found for clinic: {clinic_id}")
    
    engine = create_engine_for_clinic(database_url)
    _clinic_engines[clinic_id] = engine
    
    return engine


def get_session_maker(clinic_id: str = "default_clinic") -> sessionmaker:
    """
    Get or create a session maker for a specific clinic.
    
    Args:
        clinic_id: The clinic identifier
        
    Returns:
        SQLAlchemy sessionmaker for the clinic
    """
    if clinic_id in _clinic_session_makers:
        return _clinic_session_makers[clinic_id]
    
    engine = get_engine(clinic_id)
    session_maker = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    _clinic_session_makers[clinic_id] = session_maker
    
    return session_maker


def get_db_session(clinic_id: str = "default_clinic") -> Session:
    """
    Get a database session for a specific clinic.
    
    Args:
        clinic_id: The clinic identifier
        
    Returns:
        SQLAlchemy Session instance
    """
    SessionLocal = get_session_maker(clinic_id)
    return SessionLocal()


def get_db(clinic_id: str = "default_clinic"):
    """
    Dependency to get database session for a specific clinic.
    This is used with FastAPI's dependency injection.
    
    Args:
        clinic_id: The clinic identifier
        
    Yields:
        Database session
    """
    db = get_db_session(clinic_id)
    try:
        yield db
    finally:
        db.close()


def create_tables(clinic_id: str = "default_clinic"):
    """
    Create all tables for a specific clinic's database.
    
    Args:
        clinic_id: The clinic identifier
    """
    engine = get_engine(clinic_id)
    Base.metadata.create_all(bind=engine)


def drop_tables(clinic_id: str = "default_clinic"):
    """
    Drop all tables for a specific clinic's database.
    
    Args:
        clinic_id: The clinic identifier
    """
    engine = get_engine(clinic_id)
    Base.metadata.drop_all(bind=engine)


# Legacy support: Default engine and SessionLocal for backward compatibility
# These will use the default_clinic configuration
engine = None
SessionLocal = None

def _init_default_engine():
    """Initialize default engine for backward compatibility"""
    global engine, SessionLocal
    if engine is None:
        engine = get_engine("default_clinic")
        SessionLocal = get_session_maker("default_clinic")

# Initialize default engine on module load
try:
    _init_default_engine()
except Exception as e:
    print(f"Warning: Could not initialize default database engine: {e}")
    print("Database connections will be created per-clinic as needed.")
