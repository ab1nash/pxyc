"""
Initialize Authentication System

This script initializes the authentication system by:
1. Creating the metadata database (user registry)
2. Syncing existing users from clinic databases to the registry
3. Creating default admin users if needed
4. Cleaning up orphaned registry entries

Usage:
    python init_auth_system.py [options]
    
Options:
    --force: Drop and recreate metadata tables (WARNING: deletes all registry data)
    --sync: Sync existing users from clinic databases to registry
    --create-admins: Create default admin users for each clinic
    --cleanup: Remove orphaned registry entries (entries without corresponding clinic users)
    --all: Run all initialization steps (cleanup, sync, create-admins)

Note: Usernames must be globally unique across all clinics.
      Default admin usernames are 'admin' for default_clinic and 'admin_<clinic_id>' for others.
"""
import sys
import os
import argparse
from sqlalchemy.orm import Session

# Add app to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.metadata_db import (
    create_metadata_tables,
    drop_metadata_tables,
    get_metadata_session
)
from app.database import get_db_session
from app.clinic_config import get_clinic_config
from app.repositories.user_registry_repository import UserRegistryRepository
from app.repositories.user_repository import UserRepository
from app.models.database_models import User


def init_metadata_db(force=False):
    """Initialize metadata database"""
    print("🔧 Initializing metadata database...")
    
    if force:
        print("⚠️  WARNING: Dropping existing metadata tables...")
        drop_metadata_tables()
    
    create_metadata_tables()
    print("✅ Metadata database initialized")


def sync_users_to_registry():
    """
    Sync all users from clinic databases to central registry.
    This is needed when migrating from the old system.
    """
    print("\n📋 Syncing users from clinic databases to central registry...")
    
    clinic_config = get_clinic_config()
    all_clinics = clinic_config.get_all_clinics()
    
    metadata_db = get_metadata_session()
    registry_repo = UserRegistryRepository(metadata_db)
    
    total_synced = 0
    total_skipped = 0
    
    for clinic_id in all_clinics:
        print(f"\n  Processing clinic: {clinic_id}")
        
        # Get all users from this clinic
        clinic_db = get_db_session(clinic_id)
        try:
            users = clinic_db.query(User).all()
            print(f"    Found {len(users)} users")
            
            for user in users:
                # Check if already in registry
                existing = registry_repo.get_by_username(user.username)
                if existing:
                    print(f"    ⏭️  Skipping {user.username} (already in registry)")
                    total_skipped += 1
                    continue
                
                # Add to registry
                try:
                    registry_repo.create(
                        username=user.username,
                        email=user.email,
                        clinic_id=clinic_id
                    )
                    print(f"    ✅ Added {user.username} to registry")
                    total_synced += 1
                except Exception as e:
                    print(f"    ❌ Error adding {user.username}: {e}")
        
        finally:
            clinic_db.close()
    
    metadata_db.close()
    
    print(f"\n📊 Sync Summary:")
    print(f"   Total synced: {total_synced}")
    print(f"   Total skipped: {total_skipped}")
    print("✅ User sync complete")


def create_default_admin_users():
    """
    Create default admin users for each clinic if they don't exist.
    This ensures each clinic has at least one admin to manage other users.
    """
    print("\n👤 Creating default admin users (if needed)...")
    
    from app.services.user_service import UserService
    from app.core.auth_core.jwt_handler import get_password_hash
    
    clinic_config = get_clinic_config()
    all_clinics = clinic_config.get_all_clinics()
    
    for clinic_id in all_clinics:
        print(f"\n  Checking clinic: {clinic_id}")
        
        clinic_db = get_db_session(clinic_id)
        try:
            user_service = UserService(clinic_db)
            
            # Check if clinic has any admin users
            admins = user_service.get_admins(clinic_id)
            
            if len(admins) > 0:
                print(f"    ✅ Clinic already has {len(admins)} admin user(s)")
                continue
            
            # Create default admin with clinic-specific username
            # Username must be globally unique across all clinics
            if clinic_id == "default_clinic":
                admin_username = "admin"
            elif clinic_id in ["pine_valley_clinic", "oakwood_behavioral", "riverside_wellness"]:
                # Legacy format for existing clinics
                admin_username = f"admin_{clinic_id}"
            else:
                # New format: admin_clinicName (prefix-based)
                admin_username = f"admin_{clinic_id}"
            admin_email = f"admin@{clinic_id}.pxyc.local"
            
            default_admins = [
                {
                    'username': admin_username,
                    'email': admin_email,
                    'full_name': f'System Administrator ({clinic_id})',
                    'role': 'admin',
                    'password': 'turtlepwd12341',
                }
            ]
            
            # Create default admin
            print(f"    📝 Creating default admin user...")
            for admin_data in default_admins:
                try:
                    # Check if username already exists in clinic database
                    existing = user_service.get_user_by_username(admin_data['username'], clinic_id)
                    if existing:
                        print(f"       ⏭️  User '{admin_data['username']}' already exists in clinic database")
                        continue
                    
                    # Check if username already exists in central registry
                    metadata_db = get_metadata_session()
                    try:
                        registry_repo = UserRegistryRepository(metadata_db)
                        if registry_repo.username_exists(admin_data['username']):
                            print(f"       ⏭️  Username '{admin_data['username']}' already exists in central registry")
                            continue
                    finally:
                        metadata_db.close()
                    
                    # Create user (will also register in central registry)
                    user_data = admin_data.copy()
                    user_data['hashed_password'] = get_password_hash(user_data.pop('password'))
                    
                    user = user_service.create_user(clinic_id, user_data)
                    print(f"       ✅ Created admin user: {user.username}")
                    print(f"          Email: {user.email}")
                    print(f"          Default password: turtlepwd12341")
                
                except Exception as e:
                    print(f"       ❌ Error creating admin: {e}")
        
        finally:
            clinic_db.close()
    
    print("\n✅ Default admin users created")


def cleanup_orphaned_registry_entries():
    """
    Remove registry entries that don't have corresponding users in clinic databases.
    This can happen if registry creation succeeded but clinic user creation failed.
    Also removes entries with invalid clinic IDs.
    """
    print("\n🧹 Cleaning up orphaned registry entries...")
    
    metadata_db = get_metadata_session()
    try:
        from app.models.user_registry import UserRegistry
        registry_repo = UserRegistryRepository(metadata_db)
        
        # Get valid clinic IDs
        clinic_config = get_clinic_config()
        valid_clinic_ids = set(clinic_config.get_all_clinics())
        
        all_entries = metadata_db.query(UserRegistry).all()
        orphaned_count = 0
        
        for entry in all_entries:
            # Check if clinic_id is valid
            if entry.clinic_id not in valid_clinic_ids:
                print(f"   🗑️  Removing entry with invalid clinic_id: {entry.username} ({entry.clinic_id})")
                registry_repo.delete(entry.username)
                orphaned_count += 1
                continue
            
            try:
                clinic_db = get_db_session(entry.clinic_id)
            except ValueError as e:
                # Invalid clinic_id - remove the orphaned entry
                print(f"   🗑️  Removing entry with invalid clinic_id: {entry.username} ({entry.clinic_id})")
                registry_repo.delete(entry.username)
                orphaned_count += 1
                continue
            
            # Check if user exists in their clinic database
            try:
                user = clinic_db.query(User).filter(User.username == entry.username).first()
                if not user:
                    print(f"   🗑️  Removing orphaned entry: {entry.username} ({entry.clinic_id})")
                    registry_repo.delete(entry.username)
                    orphaned_count += 1
            finally:
                clinic_db.close()
        
        if orphaned_count > 0:
            print(f"   Removed {orphaned_count} orphaned entries")
        else:
            print("   No orphaned entries found")
        
        print("✅ Cleanup complete")
    
    finally:
        metadata_db.close()


def verify_setup():
    """Verify the authentication system is set up correctly"""
    print("\n🔍 Verifying authentication system setup...")
    
    metadata_db = get_metadata_session()
    try:
        registry_repo = UserRegistryRepository(metadata_db)
        
        # Count total users in registry
        from app.models.user_registry import UserRegistry
        total_users = metadata_db.query(UserRegistry).count()
        
        print(f"   Total users in registry: {total_users}")
        
        # Count by clinic and verify consistency
        clinic_config = get_clinic_config()
        inconsistencies = []
        
        for clinic_id in clinic_config.get_all_clinics():
            registry_users = registry_repo.get_by_clinic(clinic_id)
            
            # Count actual users in clinic database
            try:
                clinic_db = get_db_session(clinic_id)
                try:
                    actual_users = clinic_db.query(User).filter(User.clinic_id == clinic_id).all()
                    actual_count = len(actual_users)
                    registry_count = len(registry_users)
                    
                    print(f"   - {clinic_id}: {registry_count} in registry, {actual_count} in clinic DB", end="")
                    
                    if registry_count != actual_count:
                        print(" ⚠️  MISMATCH")
                        inconsistencies.append(clinic_id)
                    else:
                        print(" ✅")
                finally:
                    clinic_db.close()
            except ValueError as e:
                print(f"   - {clinic_id}: ERROR - {e}")
                inconsistencies.append(clinic_id)
        
        if inconsistencies:
            print(f"\n⚠️  WARNING: Found inconsistencies in {len(inconsistencies)} clinic(s)")
            print("   Run with --cleanup flag to fix orphaned registry entries")
        else:
            print("\n✅ All clinics are consistent")
        
        print("✅ Verification complete")
        
        if total_users == 0:
            print("\n⚠️  WARNING: No users found in registry!")
            print("   Run with --sync flag to sync existing users")
    
    finally:
        metadata_db.close()


def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Initialize authentication system')
    parser.add_argument('--force', action='store_true', help='Drop and recreate metadata tables')
    parser.add_argument('--sync', action='store_true', help='Sync users from clinic databases')
    parser.add_argument('--create-admins', action='store_true', help='Create default admin users')
    parser.add_argument('--cleanup', action='store_true', help='Clean up orphaned registry entries')
    parser.add_argument('--all', action='store_true', help='Run all initialization steps')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("🔐 Pxyc Authentication System Initialization")
    print("=" * 60)
    
    try:
        # Initialize metadata database
        init_metadata_db(force=args.force)
        
        # Cleanup orphaned entries if requested (do this before sync)
        if args.cleanup or args.all:
            cleanup_orphaned_registry_entries()
        
        # Sync users if requested
        if args.sync or args.all:
            sync_users_to_registry()
        
        # Create default admin users if requested
        if args.create_admins or args.all:
            create_default_admin_users()
        
        # Verify setup
        verify_setup()
        
        print("\n" + "=" * 60)
        print("✅ Authentication system initialization complete!")
        print("=" * 60)
        print("\n📝 Next steps:")
        print("   1. Start the backend server: python main.py")
        print("   2. Open http://localhost:3000/login in your browser")
        print("   3. Login with default admin credentials:")
        print("      - default_clinic: username='admin', password='turtlepwd12341'")
        print("      - Other clinics: username='admin_<clinic_id>', password='turtlepwd12341'")
        print("\n📌 Note: Usernames must be globally unique across all clinics")
        print("\n")
        
    except Exception as e:
        print(f"\n❌ Error during initialization: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
