#!/usr/bin/env python3
"""
Clinic Management Script

Utility script for managing per-clinic databases in Pxyc Phase 2.
Each clinic has its own isolated database instance.

Usage:
    python manage_clinics.py list                    # List all configured clinics
    python manage_clinics.py init --clinic <id>      # Initialize a specific clinic
    python manage_clinics.py init --all              # Initialize all clinics
    python manage_clinics.py reset --clinic <id>     # Reset a clinic database (drop & recreate)
"""

import argparse
import logging
import sys
import os

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.clinic_config import get_clinic_config
from init_db import create_db_tables, drop_db_tables, init_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def list_clinics():
    """List all configured clinics"""
    clinic_config = get_clinic_config()
    clinics = clinic_config.get_all_clinics()
    
    logger.info("📋 Configured Clinics:")
    logger.info("=" * 60)
    for clinic_id in clinics:
        db_url = clinic_config.get_database_url(clinic_id)
        # Mask password in URL for display
        display_url = db_url.split('@')[0].split(':')[0] + ":***@" + db_url.split('@')[1] if '@' in db_url else db_url
        logger.info(f"  • {clinic_id}")
        logger.info(f"    Database: {display_url}")
    logger.info("=" * 60)
    logger.info(f"Total: {len(clinics)} clinic(s)")


def initialize_clinic(clinic_id: str, force: bool = False):
    """
    Initialize a clinic database
    
    Args:
        clinic_id: The clinic identifier
        force: If True, drop existing tables first
    """
    logger.info(f"🏥 Initializing clinic: {clinic_id}")
    
    try:
        if force:
            logger.warning(f"⚠️  Dropping existing tables for {clinic_id}")
            drop_db_tables(clinic_id)
        
        create_db_tables(clinic_id)
        init_db(clinic_id)
        logger.info(f"✅ Successfully initialized {clinic_id}")
        return True
    except Exception as e:
        logger.error(f"❌ Failed to initialize {clinic_id}: {e}")
        return False


def initialize_all_clinics(force: bool = False):
    """
    Initialize all configured clinics
    
    Args:
        force: If True, drop existing tables first
    """
    clinic_config = get_clinic_config()
    clinics = clinic_config.get_all_clinics()
    
    logger.info(f"🚀 Initializing {len(clinics)} clinic database(s)...")
    logger.info("=" * 60)
    
    success_count = 0
    failed_clinics = []
    
    for clinic_id in clinics:
        if initialize_clinic(clinic_id, force):
            success_count += 1
        else:
            failed_clinics.append(clinic_id)
    
    logger.info("=" * 60)
    logger.info(f"✅ Successfully initialized: {success_count}/{len(clinics)}")
    
    if failed_clinics:
        logger.error(f"❌ Failed clinics: {', '.join(failed_clinics)}")
        return False
    
    return True


def reset_clinic(clinic_id: str):
    """
    Reset a clinic database (drop and recreate)
    
    Args:
        clinic_id: The clinic identifier
    """
    logger.warning(f"🔄 Resetting clinic: {clinic_id}")
    logger.warning("⚠️  This will DELETE ALL DATA for this clinic!")
    
    # In production, you might want to add a confirmation prompt here
    return initialize_clinic(clinic_id, force=True)


def main():
    parser = argparse.ArgumentParser(
        description="Pxyc Clinic Management Tool - Manage per-clinic databases",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python manage_clinics.py list
  python manage_clinics.py init --clinic pine_valley_clinic
  python manage_clinics.py init --all
  python manage_clinics.py reset --clinic pine_valley_clinic
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")
    
    # List command
    subparsers.add_parser("list", help="List all configured clinics")
    
    # Init command
    init_parser = subparsers.add_parser("init", help="Initialize clinic database(s)")
    init_group = init_parser.add_mutually_exclusive_group(required=True)
    init_group.add_argument("--clinic", type=str, help="Clinic ID to initialize")
    init_group.add_argument("--all", action="store_true", help="Initialize all clinics")
    init_parser.add_argument("--force", action="store_true", help="Drop existing tables first")
    
    # Reset command
    reset_parser = subparsers.add_parser("reset", help="Reset a clinic database (drops all data)")
    reset_parser.add_argument("--clinic", type=str, required=True, help="Clinic ID to reset")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    try:
        if args.command == "list":
            list_clinics()
        
        elif args.command == "init":
            if args.all:
                success = initialize_all_clinics(args.force)
            else:
                success = initialize_clinic(args.clinic, args.force)
            
            return 0 if success else 1
        
        elif args.command == "reset":
            success = reset_clinic(args.clinic)
            return 0 if success else 1
        
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

