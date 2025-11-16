"""
Run FHIR models migration

This script applies the migration to add FHIR tables to all clinic databases.
"""
import os
from alembic import command
from alembic.config import Config
from app.database import get_all_clinic_dbs, get_session_for_clinic

def run_migration():
    """Apply FHIR migration to all clinic databases"""
    print("=" * 60)
    print("Running FHIR Models Migration")
    print("=" * 60)
    
    # Get alembic config
    alembic_cfg = Config("alembic.ini")
    
    # Get list of clinic databases
    clinic_dbs = get_all_clinic_dbs()
    print(f"\nFound {len(clinic_dbs)} clinic databases")
    
    for db_name in clinic_dbs:
        print(f"\n{'='*60}")
        print(f"Migrating database: {db_name}")
        print(f"{'='*60}")
        
        # Set database URL for this clinic
        db_path = f"sqlite:///{db_name}.db"
        alembic_cfg.set_main_option('sqlalchemy.url', db_path)
        
        try:
            # Run upgrade
            command.upgrade(alembic_cfg, "head")
            print(f"✅ Successfully migrated {db_name}")
        except Exception as e:
            print(f"❌ Error migrating {db_name}: {e}")
    
    print("\n" + "="*60)
    print("Migration Complete")
    print("="*60)

if __name__ == "__main__":
    run_migration()

