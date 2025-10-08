#!/usr/bin/env python3
"""
Generate Tenant-Specific Gazetteers
One-time setup script to create patient name lists per clinic

Usage:
    python scripts/generate_tenant_gazetteers.py --tenant-id clinic_abc
    python scripts/generate_tenant_gazetteers.py --all
"""

import sys
import os
from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import get_db_url
from app.clinic_config import get_clinic_db_url


def generate_patient_names_gazetteer(tenant_id: str, output_dir: str):
    """
    Generate patient names gazetteer for a specific tenant
    Extracts unique first and last names from patient records
    """
    print(f"\n📋 Generating gazetteer for tenant: {tenant_id}")
    
    # Get tenant-specific database URL
    try:
        db_url = get_clinic_db_url(tenant_id)
    except Exception as e:
        print(f"❌ Could not get DB URL for tenant {tenant_id}: {e}")
        return False
    
    # Create engine and session
    engine = create_engine(db_url)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        # Extract unique first names
        query = text("""
            SELECT DISTINCT LOWER(first_name) as name 
            FROM patients 
            WHERE first_name IS NOT NULL 
            AND first_name != ''
            ORDER BY name
        """)
        result = session.execute(query)
        first_names = [row.name for row in result if row.name]
        
        # Extract unique last names
        query = text("""
            SELECT DISTINCT LOWER(last_name) as name 
            FROM patients 
            WHERE last_name IS NOT NULL 
            AND last_name != ''
            ORDER BY name
        """)
        result = session.execute(query)
        last_names = [row.name for row in result if row.name]
        
        # Combine for full patient names list
        all_names = sorted(set(first_names + last_names))
        
        # Create output file
        output_file = os.path.join(output_dir, f"{tenant_id}_patient_names.txt")
        os.makedirs(output_dir, exist_ok=True)
        
        with open(output_file, 'w') as f:
            for name in all_names:
                f.write(f"{name}\n")
        
        print(f"✅ Generated gazetteer: {output_file}")
        print(f"   - Total unique names: {len(all_names)}")
        print(f"   - First names: {len(first_names)}")
        print(f"   - Last names: {len(last_names)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error generating gazetteer: {e}")
        return False
        
    finally:
        session.close()


def generate_provider_whitelist(tenant_id: str, output_dir: str):
    """
    Generate provider names whitelist for a specific tenant
    These names will be preserved (not redacted) if configured
    """
    print(f"\n👨‍⚕️ Generating provider whitelist for tenant: {tenant_id}")
    
    try:
        db_url = get_clinic_db_url(tenant_id)
    except Exception as e:
        print(f"❌ Could not get DB URL for tenant {tenant_id}: {e}")
        return False
    
    engine = create_engine(db_url)
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        # Extract provider names
        query = text("""
            SELECT DISTINCT LOWER(first_name) as first, LOWER(last_name) as last
            FROM users
            WHERE role IN ('doctor', 'admin')
            AND first_name IS NOT NULL
            AND last_name IS NOT NULL
            ORDER BY last
        """)
        result = session.execute(query)
        
        provider_names = []
        for row in result:
            if row.first and row.last:
                provider_names.append(row.first)
                provider_names.append(row.last)
                provider_names.append(f"{row.first} {row.last}")
        
        # Remove duplicates and sort
        provider_names = sorted(set(provider_names))
        
        # Create output file
        output_file = os.path.join(output_dir, f"{tenant_id}_provider_whitelist.txt")
        os.makedirs(output_dir, exist_ok=True)
        
        with open(output_file, 'w') as f:
            for name in provider_names:
                f.write(f"{name}\n")
        
        print(f"✅ Generated provider whitelist: {output_file}")
        print(f"   - Total provider names: {len(provider_names)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error generating provider whitelist: {e}")
        return False
        
    finally:
        session.close()


def main():
    """Main execution"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Generate tenant-specific gazetteers for Safe Harbor"
    )
    parser.add_argument(
        '--tenant-id',
        help='Specific tenant ID to process'
    )
    parser.add_argument(
        '--all',
        action='store_true',
        help='Process all tenants'
    )
    parser.add_argument(
        '--output-dir',
        default='data/gazetteers/tenant_specific',
        help='Output directory for gazetteer files'
    )
    parser.add_argument(
        '--skip-providers',
        action='store_true',
        help='Skip provider whitelist generation'
    )
    
    args = parser.parse_args()
    
    # Determine output directory
    script_dir = Path(__file__).parent.parent
    output_dir = script_dir / args.output_dir
    
    print("=" * 60)
    print("🔒 Safe Harbor Tenant Gazetteer Generator")
    print("=" * 60)
    
    success_count = 0
    fail_count = 0
    
    if args.all:
        # Get all tenant IDs (implement based on your tenant storage)
        print("\n⚠️  --all flag: Implement tenant discovery in your codebase")
        print("For now, run with --tenant-id for each clinic")
        return
    
    elif args.tenant_id:
        tenant_id = args.tenant_id
        
        # Generate patient names gazetteer
        if generate_patient_names_gazetteer(tenant_id, str(output_dir)):
            success_count += 1
        else:
            fail_count += 1
        
        # Generate provider whitelist
        if not args.skip_providers:
            if generate_provider_whitelist(tenant_id, str(output_dir)):
                success_count += 1
            else:
                fail_count += 1
    
    else:
        parser.print_help()
        return
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Summary")
    print("=" * 60)
    print(f"✅ Successful: {success_count}")
    print(f"❌ Failed: {fail_count}")
    print("\n💡 Next steps:")
    print("1. Review generated files in:", output_dir)
    print("2. Test Safe Harbor with tenant-specific gazetteers")
    print("3. Run manual review sampling to validate coverage")


if __name__ == "__main__":
    main()
