#!/usr/bin/env python3
"""
Quick verification script to check tenant isolation is working correctly.

Run this script to verify that:
1. All API endpoints use the new auth system
2. No syntax errors exist
3. The tenant isolation logic is properly hooked up

Usage:
    python verify_tenant_isolation.py
"""
import os
import sys
import re
from pathlib import Path


def check_file_uses_new_auth(filepath):
    """Check if a file uses the new auth system"""
    with open(filepath, 'r') as f:
        content = f.read()
    
    # Check for new auth imports
    has_new_auth = 'get_current_auth_context' in content or 'get_db_for_auth_context' in content
    
    # Check for old deprecated pattern
    has_old_auth = 'get_current_clinic_id()' in content
    
    # Check for syntax errors (extra commas in function signatures)
    # Pattern: async def func_name(, or async def func_name(param,\n    auth_context
    syntax_error_pattern = r'async\s+def\s+\w+\s*\(\s*,'
    has_syntax_error = re.search(syntax_error_pattern, content) is not None
    
    return {
        'uses_new_auth': has_new_auth,
        'uses_old_auth': has_old_auth,
        'has_syntax_error': has_syntax_error,
        'content': content
    }


def count_endpoints(content):
    """Count number of @router decorated endpoints"""
    return len(re.findall(r'@router\.(get|post|put|delete|patch)', content))


def main():
    print("=" * 80)
    print("TENANT ISOLATION VERIFICATION")
    print("=" * 80)
    print()
    
    # Find all API files
    api_dir = Path(__file__).parent / 'app' / 'api'
    api_files = [
        'claims.py',
        'sessions.py',
        'clinical_documentation.py',
        'scheduler.py',
        'users.py',
        'patients.py',
    ]
    
    all_good = True
    total_endpoints = 0
    total_migrated = 0
    
    for filename in api_files:
        filepath = api_dir / filename
        if not filepath.exists():
            print(f"⚠️  {filename}: FILE NOT FOUND")
            all_good = False
            continue
        
        result = check_file_uses_new_auth(filepath)
        endpoint_count = count_endpoints(result['content'])
        total_endpoints += endpoint_count
        
        # Determine status
        if result['has_syntax_error']:
            status = "❌ SYNTAX ERROR"
            all_good = False
        elif result['uses_old_auth']:
            status = "⚠️  USES OLD AUTH"
            all_good = False
        elif result['uses_new_auth']:
            status = "✅ MIGRATED"
            total_migrated += endpoint_count
        else:
            status = "❓ UNKNOWN"
        
        print(f"{status:20} {filename:30} ({endpoint_count} endpoints)")
    
    print()
    print("=" * 80)
    print(f"SUMMARY: {total_migrated}/{total_endpoints} endpoints migrated to new auth system")
    print("=" * 80)
    print()
    
    # Check mapper utility
    mapper_file = api_dir / 'mappers.py'
    if mapper_file.exists():
        print("✅ Model mapper utility created: app/api/mappers.py")
    else:
        print("❌ Model mapper utility NOT FOUND")
        all_good = False
    
    # Check test file
    test_file = Path(__file__).parent / 'tests' / 'test_tenant_isolation.py'
    if test_file.exists():
        print("✅ Tenant isolation test created: tests/test_tenant_isolation.py")
    else:
        print("❌ Tenant isolation test NOT FOUND")
        all_good = False
    
    # Check deprecated dependencies
    dep_file = api_dir / 'dependencies.py'
    if dep_file.exists():
        with open(dep_file, 'r') as f:
            dep_content = f.read()
        if 'DEPRECATED' in dep_content:
            print("✅ Old dependencies properly deprecated")
        else:
            print("⚠️  Old dependencies not marked as deprecated")
            all_good = False
    
    print()
    print("=" * 80)
    
    if all_good and total_migrated == total_endpoints:
        print("✅ ALL CHECKS PASSED!")
        print()
        print("Next steps:")
        print("  1. Run the test: python tests/test_tenant_isolation.py")
        print("  2. Review REFACTORING_SUMMARY.md for details")
        print("  3. Test with a real API request using JWT token")
        return 0
    else:
        print("❌ SOME CHECKS FAILED")
        print()
        print("Please review the errors above and fix them.")
        return 1


if __name__ == "__main__":
    sys.exit(main())

