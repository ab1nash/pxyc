import logging
import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal
from app.services.user_service import UserService
from app.repositories.user_repository import UserRepository
from app.repositories.medical_code_repository import MedicalCodeRepository

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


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
    logger.info("🚀 Initializing Pxyc Database...")
    init_db()
    logger.info("✅ Database initialization check complete!")
