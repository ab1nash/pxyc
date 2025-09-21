"""
Database purge and initialization script
"""
import os
import sys

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.database import Base, engine
import init_db

def drop_tables():
    """Drop all database tables"""
    print("Dropping all database tables...")
    Base.metadata.drop_all(bind=engine)
    print("✅ Database tables dropped successfully!")

def main():
    """Main purge and initialization function"""
    print("🔥 Purging and re-initializing Pxyc Database...")
    print("=" * 50)
    
    # Drop all tables first
    drop_tables()
    
    # Run the original init_db script
    init_db.main()
    
    print("=" * 50)
    print("✅ Database purge and initialization complete!")

if __name__ == "__main__":
    main()
