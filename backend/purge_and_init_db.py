"""
Database purge and initialization script
"""
import os
import sys
import subprocess

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import drop_tables as drop_tables_for_clinic
from app.clinic_config import get_clinic_config

def main():
    """Main purge and initialization function"""
    print("🔥 Purging and re-initializing Pxyc Database...")
    print("=" * 50)

    # Get all clinic IDs
    clinic_config = get_clinic_config()
    clinics = clinic_config.get_all_clinics()

    print(f"Found {len(clinics)} clinic(s): {', '.join(clinics)}")
    print()

    # Drop tables for all clinics
    print("Dropping all database tables...")
    for clinic_id in clinics:
        try:
            drop_tables_for_clinic(clinic_id)
            print(f"✅ Dropped tables for {clinic_id}")
        except Exception as e:
            print(f"⚠️  Error dropping tables for {clinic_id}: {e}")

    print()
    print("Re-initializing databases...")

    # Run init_db.py as a subprocess
    result = subprocess.run(
        [sys.executable, "init_db.py", "--force"],
        cwd=os.path.dirname(os.path.abspath(__file__)),
    )

    if result.returncode == 0:
        print("=" * 50)
        print("✅ Database purge and initialization complete!")
    else:
        print("=" * 50)
        print("❌ Database initialization failed!")
        sys.exit(1)

if __name__ == "__main__":
    main()
