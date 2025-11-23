"""
Clinic Configuration and Database Mapping

This module manages the mapping between clinics and their respective databases.
Each clinic has its own isolated database instance for security and compliance.

In production, this will map to separate Cloud SQL instances.
In development, this maps to separate SQLite databases.
"""
import os
import json
from typing import Dict, Optional
from dotenv import load_dotenv

load_dotenv()


class ClinicConfig:
    """
    Manages clinic-to-database mapping configuration.
    
    The mapping can be stored in:
    1. Environment variable CLINIC_DB_MAPPING (JSON string)
    2. A JSON file specified by CLINIC_DB_CONFIG_FILE
    3. Default in-memory mapping for development
    """

    def __init__(self):
        self._clinic_db_map: Dict[str, Dict[str, str]] = {}
        self._load_config()

    def _load_config(self):
        """Load clinic-to-database mapping from configuration sources"""

        # Try loading from JSON file first
        config_file = os.getenv("CLINIC_DB_CONFIG_FILE")
        if config_file and os.path.exists(config_file):
            with open(config_file, 'r') as f:
                self._clinic_db_map = json.load(f)
            return

        # Try loading from environment variable
        clinic_mapping_json = os.getenv("CLINIC_DB_MAPPING")
        if clinic_mapping_json:
            self._clinic_db_map = json.loads(clinic_mapping_json)
            return

        # Default configuration for development/testing
        self._load_default_dev_config()

    def _load_default_dev_config(self):
        """Load default development configuration with multiple test clinics"""

        # Check if we're in GCP environment
        if os.getenv("INSTANCE_CONNECTION_NAME"):
            # GCP Cloud SQL configuration
            # Each clinic maps to a different Cloud SQL database
            db_user = os.getenv("DB_USER", "postgres")
            db_socket_dir = os.getenv("DB_SOCKET_DIR", "/cloudsql")
            instance_connection_name = os.getenv("INSTANCE_CONNECTION_NAME")

            # For now, use the same instance but different databases
            # In production, you'd configure different instances per clinic
            self._clinic_db_map = {
                "pine_valley_clinic": {
                    "db_name": "pine_valley_db",
                    "instance_connection_name": instance_connection_name,
                    "db_user": db_user,
                    "db_socket_dir": db_socket_dir,
                    "db_type": "postgresql",
                },
                "oakwood_behavioral": {
                    "db_name": "oakwood_db",
                    "instance_connection_name": instance_connection_name,
                    "db_user": db_user,
                    "db_socket_dir": db_socket_dir,
                    "db_type": "postgresql",
                },
                "riverside_wellness": {
                    "db_name": "riverside_db",
                    "instance_connection_name": instance_connection_name,
                    "db_user": db_user,
                    "db_socket_dir": db_socket_dir,
                    "db_type": "postgresql",
                },
                "summitBH": {
                    "db_name": "summit_db",
                    "instance_connection_name": instance_connection_name,
                    "db_user": db_user,
                    "db_socket_dir": db_socket_dir,
                    "db_type": "postgresql",
                },
                "cornerstoneBH": {
                    "db_name": "cornerstone_db",
                    "instance_connection_name": instance_connection_name,
                    "db_user": db_user,
                    "db_socket_dir": db_socket_dir,
                    "db_type": "postgresql",
                },
                "harmonyBH": {
                    "db_name": "harmony_db",
                    "instance_connection_name": instance_connection_name,
                    "db_user": db_user,
                    "db_socket_dir": db_socket_dir,
                    "db_type": "postgresql",
                },
                # Keep default_clinic for backward compatibility during migration
                "default_clinic": {
                    "db_name": os.getenv("DB_NAME", "pxyc_db"),
                    "instance_connection_name": instance_connection_name,
                    "db_user": db_user,
                    "db_socket_dir": db_socket_dir,
                    "db_type": "postgresql",
                },
            }
        else:
            # Local development with SQLite
            self._clinic_db_map = {
                "pine_valley_clinic": {
                    "db_path": "./pine_valley_clinic.db",
                    "db_type": "sqlite",
                },
                "oakwood_behavioral": {
                    "db_path": "./oakwood_behavioral.db",
                    "db_type": "sqlite",
                },
                "riverside_wellness": {
                    "db_path": "./riverside_wellness.db",
                    "db_type": "sqlite",
                },
                "summitBH": {
                    "db_path": "./summitBH.db",
                    "db_type": "sqlite",
                },
                "cornerstoneBH": {
                    "db_path": "./cornerstoneBH.db",
                    "db_type": "sqlite",
                },
                "harmonyBH": {
                    "db_path": "./harmonyBH.db",
                    "db_type": "sqlite",
                },
                # Keep default_clinic for backward compatibility
                "default_clinic": {
                    "db_path": os.getenv("DATABASE_URL", "sqlite:///./pxyc.db").replace(
                        "sqlite:///", ""
                    ),
                    "db_type": "sqlite",
                },
            }

    def get_database_url(self, clinic_id: str) -> Optional[str]:
        """
        Get the database URL for a specific clinic.
        
        Args:
            clinic_id: The clinic identifier
            
        Returns:
            Database URL string for SQLAlchemy, or None if clinic not found
        """
        if clinic_id not in self._clinic_db_map:
            return None

        clinic_config = self._clinic_db_map[clinic_id]

        if clinic_config["db_type"] == "sqlite":
            db_path = clinic_config["db_path"]
            return f"sqlite:///{db_path}"

        elif clinic_config["db_type"] == "postgresql":
            from urllib.parse import quote_plus

            # Validate required fields for PostgreSQL configuration
            required_fields = [
                "db_user",
                "db_name",
                "db_socket_dir",
                "instance_connection_name",
            ]
            missing_fields = [
                field for field in required_fields if field not in clinic_config
            ]

            if missing_fields:
                raise ValueError(
                    f"Missing required fields in clinic configuration for {clinic_id}: {missing_fields}. "
                    f"Please check your CLINIC_DB_MAPPING secret or clinic configuration file."
                )

            db_user = clinic_config["db_user"]
            # Get password from environment (should be from Secret Manager in production)
            db_pass = quote_plus(os.getenv("DB_PASSWORD", ""))
            db_name = clinic_config["db_name"]
            db_socket_dir = clinic_config["db_socket_dir"]
            instance_connection_name = clinic_config["instance_connection_name"]

            return (
                f"postgresql+psycopg2://{db_user}:{db_pass}@/{db_name}"
                f"?host={db_socket_dir}/{instance_connection_name}"
            )

        return None

    def get_all_clinics(self) -> list[str]:
        """Get list of all configured clinic IDs"""
        return list(self._clinic_db_map.keys())

    def clinic_exists(self, clinic_id: str) -> bool:
        """Check if a clinic configuration exists"""
        return clinic_id in self._clinic_db_map

    def add_clinic(self, clinic_id: str, config: Dict[str, str]):
        """
        Add a new clinic configuration.
        
        Args:
            clinic_id: The clinic identifier
            config: Database configuration dictionary
        """
        self._clinic_db_map[clinic_id] = config

    def save_config(self, filepath: str):
        """
        Save the current configuration to a JSON file.
        
        Args:
            filepath: Path to save the configuration file
        """
        with open(filepath, 'w') as f:
            json.dump(self._clinic_db_map, f, indent=2)


# Global clinic configuration instance
_clinic_config = None


def get_clinic_config() -> ClinicConfig:
    """Get the global clinic configuration instance"""
    global _clinic_config
    if _clinic_config is None:
        _clinic_config = ClinicConfig()
    return _clinic_config
