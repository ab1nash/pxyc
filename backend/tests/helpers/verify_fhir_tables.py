"""
Verify FHIR tables exist in database

Run this after migration to check all tables were created.
"""
import sqlite3
import os

def verify_tables(db_path):
    """Check if FHIR tables exist in database"""
    if not os.path.exists(db_path):
        print(f"❌ Database not found: {db_path}")
        return False
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Expected tables
    expected_tables = [
        'organizations',
        'providers',
        'payers',
        'visit_types',
        'prior_authorizations'
    ]
    
    print(f"\n{'='*60}")
    print(f"Checking database: {db_path}")
    print(f"{'='*60}")
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    existing_tables = [row[0] for row in cursor.fetchall()]
    
    all_exist = True
    for table in expected_tables:
        if table in existing_tables:
            # Count rows
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            print(f"✅ {table:<25} ({count} rows)")
        else:
            print(f"❌ {table:<25} MISSING")
            all_exist = False
    
    conn.close()
    return all_exist

if __name__ == "__main__":
    # Check main database
    main_db = "pxyc.db"
    
    if verify_tables(main_db):
        print("\n✅ All FHIR tables exist!")
    else:
        print("\n❌ Some FHIR tables are missing")
        print("\nTo create tables, run:")
        print("  alembic upgrade head")

