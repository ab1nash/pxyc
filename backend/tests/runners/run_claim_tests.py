#!/usr/bin/env python3
"""
Quick test runner for claim generation e2e tests
"""
import subprocess
import sys

def main():
    """Run claim generation e2e tests"""
    print("=" * 70)
    print("Running Claim Generation E2E Tests")
    print("=" * 70)
    print()
    
    # Run pytest with verbose output
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "tests/test_claim_generation_e2e.py",
            "-v",
            "-s",
            "--tb=short",
            "--color=yes"
        ],
        cwd="."
    )
    
    print()
    print("=" * 70)
    if result.returncode == 0:
        print("✅ All claim generation tests passed!")
    else:
        print("❌ Some tests failed. Check output above.")
    print("=" * 70)
    
    return result.returncode

if __name__ == "__main__":
    sys.exit(main())

