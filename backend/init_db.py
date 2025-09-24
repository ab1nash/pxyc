import logging
import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import OperationalError
from urllib.parse import quote_plus

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app.services.user_service import UserService
from app.repositories.user_repository import UserRepository
from app.repositories.medical_code_repository import MedicalCodeRepository

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_db_connection():
    """Tries to connect to the database to verify credentials."""
    logger.info("--- Running Database Connection Test ---")

    # Reconstruct the DATABASE_URL as it would be in the app
    # This logic must match app/database.py
    instance_connection_name = os.getenv("INSTANCE_CONNECTION_NAME")
    if not instance_connection_name:
        logger.info(
            "INSTANCE_CONNECTION_NAME not set. Skipping connection test (assuming local/test environment)."
        )
        return

    db_user = os.getenv("DB_USER", "postgres")
    db_pass = os.getenv("DB_PASSWORD")
    db_name = os.getenv("DB_NAME", "pxyc_db")
    db_socket_dir = os.getenv("DB_SOCKET_DIR", "/cloudsql")

    if not db_pass:
        logger.error(
            "DB_PASSWORD environment variable is not set inside the container. Connection test failed."
        )
        return

    db_pass_encoded = quote_plus(db_pass)
    database_url = (
        f"postgresql+psycopg2://{db_user}:{db_pass_encoded}@/{db_name}"
        f"?host={db_socket_dir}/{instance_connection_name}/.s.PGSQL.5432"
    )

    try:
        engine = create_engine(database_url)
        connection = engine.connect()
        connection.close()
        logger.info(
            "✅✅✅ Database connection test SUCCEEDED. The password in the container is correct. ✅✅✅"
        )
    except OperationalError:
        logger.error(
            "❌❌❌ Database connection test FAILED. The password in the container is NOT correct. ❌❌❌"
        )
        logger.error(
            "ACTION: Please re-verify the 'another-quiet-sunday' secret in Secret Manager and redeploy."
        )
    except Exception as e:
        logger.error(f"An unexpected error occurred during the connection test: {e}")


def init_db():
    db = SessionLocal()
    try:
        user_repo = UserRepository(db)
        # Check if there are any users in the database
        if user_repo.get_user_count() > 0:
            logger.info("Database already seeded. Skipping initialization.")
            return

        logger.info("Database is empty. Seeding with initial data...")

        # Provision essential data
        # 1. Create a default admin user
        user_service = UserService(db)

        # Get admin password from environment variable
        admin_password = os.getenv("DEFAULT_ADMIN_PASSWORD", "supersecretpassword")
        if admin_password == "supersecretpassword":
            logger.warning(
                "Using default admin password. Set DEFAULT_ADMIN_PASSWORD environment variable."
            )

        admin_user = user_service.create_user(
            "default_clinic",
            {
                "username": "admin",
                "email": "admin@pxyc.com",
                "full_name": "System Administrator",
                "role": "admin",
                "hashed_password": admin_password,
                "phone": "000-000-0000",
            },
        )
        logger.info(f"Created admin user: {admin_user.username}")

        # 2. Populate medical codes
        medical_code_repo = MedicalCodeRepository(db)
        medical_code_repo.populate_initial_codes("default_clinic")
        logger.info("Populated initial medical codes.")

        logger.info("✅ Initial data populated successfully!")

    except Exception as e:
        logger.error(f"❌ Error populating initial data: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    test_db_connection()
    logger.info("🚀 Initializing Pxyc Database...")
    init_db()
    logger.info("✅ Database initialization check complete!")
