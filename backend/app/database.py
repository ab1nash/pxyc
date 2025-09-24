"""
Database configuration and session management
"""
from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import os
from dotenv import load_dotenv
from urllib.parse import quote_plus

load_dotenv()

# Check if an instance connection name is set, indicating a GCP environment
if os.getenv("INSTANCE_CONNECTION_NAME"):
    # Connect to Cloud SQL using Unix socket
    db_user = os.getenv(
        "DB_USER", "postgres"
    )  # Assumes a default, or you can set in Cloud Run
    db_pass = quote_plus(os.getenv("DB_PASSWORD"))  # Injected from Secret Manager
    db_name = os.getenv(
        "DB_NAME", "pxyc_db"
    )  # Assumes a default, or you can set in Cloud Run
    db_socket_dir = os.getenv("DB_SOCKET_DIR", "/cloudsql")
    instance_connection_name = os.getenv(
        "INSTANCE_CONNECTION_NAME"
    )  # You MUST set this in Cloud Run

    DATABASE_URL = (
        f"postgresql+psycopg2://{db_user}:{db_pass}@/{db_name}"
        f"?host={db_socket_dir}/{instance_connection_name}"
    )
else:
    # Use local database URL for development
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./pxyc.db")


# Create engine
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
else:
    engine = create_engine(DATABASE_URL)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create base class for models
Base = declarative_base()

# Metadata for table creation
metadata = MetaData()

def get_db():
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_tables():
    """Create all tables"""
    Base.metadata.create_all(bind=engine)

def drop_tables():
    """Drop all tables"""
    Base.metadata.drop_all(bind=engine)
