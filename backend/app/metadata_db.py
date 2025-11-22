"""
Metadata Database Configuration

This module manages the central metadata database that stores cross-clinic data:
- User Registry: Maps users to their clinic databases

Security Note: This is the ONLY database that contains cross-clinic references.
It is kept minimal and isolated from clinic-specific PHI data for HIPAA compliance.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

load_dotenv()


# Metadata database URL - separate from clinic databases
def get_metadata_db_url() -> str:
    """
    Construct the metadata database URL dynamically.
    In production (Cloud SQL), this reads password from secrets.
    In development, this uses the METADATA_DB_URL env var or defaults to SQLite.
    """
    # First check if METADATA_DB_URL is explicitly set (for backwards compatibility)
    explicit_url = os.getenv("METADATA_DB_URL")
    if explicit_url:
        return explicit_url

    # Check if we're in Cloud SQL environment
    if os.getenv("METADATA_DB_USER") and os.getenv("METADATA_DB_NAME"):
        db_user = os.getenv("METADATA_DB_USER")
        db_pass = quote_plus(os.getenv("METADATA_DB_PASSWORD", ""))
        db_name = os.getenv("METADATA_DB_NAME")
        db_socket_dir = os.getenv("DB_SOCKET_DIR", "/cloudsql")
        instance_connection_name = os.getenv("INSTANCE_CONNECTION_NAME")

        return (
            f"postgresql+psycopg2://{db_user}:{db_pass}@/{db_name}"
            f"?host={db_socket_dir}/{instance_connection_name}"
        )

    # Default to SQLite for local development
    return "sqlite:///pxyc_metadata.db"


METADATA_DB_URL = get_metadata_db_url()

# Create engine for metadata database
if METADATA_DB_URL.startswith("sqlite"):
    metadata_engine = create_engine(
        METADATA_DB_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
else:
    metadata_engine = create_engine(METADATA_DB_URL)

# Session maker for metadata database
MetadataSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=metadata_engine)


def get_metadata_db() -> Session:
    """
    Dependency to get metadata database session.
    This is used with FastAPI's dependency injection.
    
    Yields:
        Database session for metadata database
    """
    db = MetadataSessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_metadata_session() -> Session:
    """
    Get a metadata database session directly (not as a dependency).
    
    Returns:
        SQLAlchemy Session instance for metadata database
    """
    return MetadataSessionLocal()


def create_metadata_tables():
    """
    Create all tables in the metadata database.
    """
    from app.database import Base
    from app.models.user_registry import UserRegistry  # Import to register with Base
    from app.models.docs_analytics import DocsPageView  # Import docs analytics model

    Base.metadata.create_all(bind=metadata_engine)
    print("✅ Metadata database tables created successfully")


def drop_metadata_tables():
    """
    Drop all tables in the metadata database.
    WARNING: This will delete all data!
    """
    from app.database import Base
    from app.models.user_registry import UserRegistry  # Import to register with Base
    from app.models.docs_analytics import DocsPageView  # Import docs analytics model

    Base.metadata.drop_all(bind=metadata_engine)
    print("✅ Metadata database tables dropped successfully")


def init_metadata_db():
    """
    Initialize the metadata database.
    Creates tables if they don't exist.
    """
    try:
        create_metadata_tables()
        return True
    except Exception as e:
        print(f"❌ Error initializing metadata database: {e}")
        return False
