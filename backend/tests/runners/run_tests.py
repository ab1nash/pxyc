#!/usr/bin/env python3
"""
Test runner script for API connection tests
Industry-standard approach with pytest
"""
import subprocess
import sys
import os

def run_tests():
    """Run API connection tests with pytest"""
    print("🚀 Running API Connection Tests...")
    print("=" * 50)
    
    # Change to backend directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Set test environment variables
    env = os.environ.copy()
    env.update({
        "DATABASE_URL": "sqlite:///./test.db",
        "TESTING": "true"
    })
    
    # Run pytest with specific markers
    cmd = [
        "python", "-m", "pytest",
        "tests/test_api_connection.py",
        "-v",
        "--tb=short",
        "--cov=app",
        "--cov-report=term-missing",
        "-m", "api"
    ]
    
    try:
        result = subprocess.run(cmd, env=env, check=True)
        print("\n✅ All tests passed!")
        return 0
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Tests failed with exit code {e.returncode}")
        return e.returncode
    except FileNotFoundError:
        print("❌ pytest not found. Please install dependencies:")
        print("   pip install -r requirements.txt")
        return 1

if __name__ == "__main__":
    sys.exit(run_tests())
