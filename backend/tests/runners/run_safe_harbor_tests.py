#!/usr/bin/env python3
"""
Safe Harbor Test Runner

Runs all Safe Harbor tests with proper configuration and reporting.
"""
import sys
import subprocess
import os
from pathlib import Path

def run_tests():
    """Run Safe Harbor tests with proper setup"""
    
    # Change to backend directory
    backend_dir = Path(__file__).parent
    os.chdir(backend_dir)
    
    print("🧪 Running Safe Harbor Test Suite")
    print("=" * 50)
    
    # Test files to run
    test_files = [
        "tests/test_safe_harbor_unit.py",
        "tests/test_safe_harbor_functional.py"
    ]
    
    # Run each test file
    for test_file in test_files:
        if not os.path.exists(test_file):
            print(f"❌ Test file not found: {test_file}")
            continue
            
        print(f"\n📋 Running {test_file}")
        print("-" * 30)
        
        try:
            # Run pytest with verbose output
            result = subprocess.run([
                sys.executable, "-m", "pytest", 
                test_file, 
                "-v", 
                "--tb=short",
                "--color=yes"
            ], capture_output=True, text=True)
            
            # Print output
            if result.stdout:
                print(result.stdout)
            if result.stderr:
                print("STDERR:", result.stderr)
            
            # Check result
            if result.returncode == 0:
                print(f"✅ {test_file} - PASSED")
            else:
                print(f"❌ {test_file} - FAILED")
                
        except Exception as e:
            print(f"❌ Error running {test_file}: {e}")
    
    # Run all tests together
    print(f"\n📋 Running All Safe Harbor Tests")
    print("-" * 30)
    
    try:
        result = subprocess.run([
            sys.executable, "-m", "pytest", 
            "tests/test_safe_harbor_unit.py", 
            "tests/test_safe_harbor_functional.py",
            "-v", 
            "--tb=short",
            "--color=yes"
        ], capture_output=True, text=True)
        
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
            
        if result.returncode == 0:
            print("✅ All Safe Harbor Tests - PASSED")
        else:
            print("❌ Some Safe Harbor Tests - FAILED")
            
    except Exception as e:
        print(f"❌ Error running all tests: {e}")
    
    print("\n" + "=" * 50)
    print("🏁 Safe Harbor Test Suite Complete")

if __name__ == "__main__":
    run_tests()
