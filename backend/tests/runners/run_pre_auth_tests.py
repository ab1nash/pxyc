#!/usr/bin/env python3
"""
Test runner for Pre-Authorization functionality tests
"""
import subprocess
import sys
import os
from pathlib import Path

def run_tests():
    """Run all pre-authorization related tests"""
    print("🧪 Running Pre-Authorization Tests")
    print("=" * 50)
    
    # Get the directory containing this script
    script_dir = Path(__file__).parent
    test_dir = script_dir / "tests"
    
    # Test files to run
    test_files = [
        "test_patient_pre_auths.py",
        "test_pre_auth_categorization.py"
    ]
    
    all_passed = True
    
    for test_file in test_files:
        test_path = test_dir / test_file
        if not test_path.exists():
            print(f"❌ Test file not found: {test_file}")
            all_passed = False
            continue
            
        print(f"\n🔍 Running {test_file}...")
        print("-" * 30)
        
        try:
            # Run the test file
            result = subprocess.run(
                [sys.executable, "-m", "pytest", str(test_path), "-v", "--tb=short"],
                cwd=script_dir,
                capture_output=True,
                text=True
            )
            
            # Print output
            if result.stdout:
                print(result.stdout)
            if result.stderr:
                print("STDERR:", result.stderr)
            
            if result.returncode == 0:
                print(f"✅ {test_file} passed")
            else:
                print(f"❌ {test_file} failed")
                all_passed = False
                
        except Exception as e:
            print(f"❌ Error running {test_file}: {e}")
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 All Pre-Authorization tests passed!")
        return 0
    else:
        print("💥 Some tests failed!")
        return 1

def run_specific_test(test_name):
    """Run a specific test"""
    print(f"🔍 Running specific test: {test_name}")
    print("=" * 50)
    
    script_dir = Path(__file__).parent
    test_path = script_dir / "tests" / f"test_{test_name}.py"
    
    if not test_path.exists():
        print(f"❌ Test file not found: test_{test_name}.py")
        return 1
    
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", str(test_path), "-v", "--tb=short"],
            cwd=script_dir,
            capture_output=True,
            text=True
        )
        
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        
        return result.returncode
        
    except Exception as e:
        print(f"❌ Error running test: {e}")
        return 1

def main():
    """Main function"""
    if len(sys.argv) > 1:
        # Run specific test
        test_name = sys.argv[1]
        return run_specific_test(test_name)
    else:
        # Run all tests
        return run_tests()

if __name__ == "__main__":
    sys.exit(main())
