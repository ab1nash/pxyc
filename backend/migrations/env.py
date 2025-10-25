"""
Alembic environment configuration
"""
from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context
import os
import sys

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import Base, get_engine
from app.clinic_config import get_clinic_config
from app.models.database_models import *  # Import all models
# Import FHIR models so they're included in metadata
from app.models.organization import Organization
from app.models.provider import Provider
from app.models.payer import Payer
from app.models.visit_type import VisitType
from app.models.prior_authorization import PriorAuthorization

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Get clinic ID from environment variable or use default
# Set CLINIC_ID env var to migrate a specific clinic: CLINIC_ID=pine_valley_clinic alembic upgrade head
clinic_id = os.getenv("CLINIC_ID", "default_clinic")

# Get database URL for the clinic
clinic_config = get_clinic_config()
database_url = clinic_config.get_database_url(clinic_id)

if database_url is None:
    raise ValueError(f"No database configuration found for clinic: {clinic_id}")

print(f"Running migrations for clinic: {clinic_id}")
print(
    f"Database URL: {database_url.split('@')[0]}@..."
    if "@" in database_url
    else f"Database URL: {database_url}"
)

# Set the database URL from our application's config
# We must escape the URL for configparser, which uses % for interpolation.
config.set_main_option("sqlalchemy.url", database_url.replace("%", "%%"))

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# add your model's MetaData object here
# for 'autogenerate' support
target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline():
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
