#!/usr/bin/env python3
"""
Live API Test runner
Tests against the running API server
"""
import subprocess
import sys
import os

def run_live_tests():
    """Run live API tests"""
    print("🚀 Running Live API Connection Tests...")
    print("=" * 50)

    # Change to backend directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    # Set test environment variables
    env = os.environ.copy()
    env.update({
        "DATABASE_URL": "sqlite:///./test_live.db",
        "TESTING": "true"
    })

    # Run pytest with live API tests including scheduler
    cmd = [
        "python",
        "-m",
        "pytest",
        "tests/test_live_api.py",
        "tests/test_scheduler_e2e.py",
        "-v",
        "--tb=short",
        "-m",
        "api",
    ]

    try:
        result = subprocess.run(cmd, env=env, check=True)
        print("\n✅ All live tests passed!")
        return 0
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Tests failed with exit code {e.returncode}")
        return e.returncode
    except FileNotFoundError:
        print("❌ pytest not found. Please install dependencies:")
        print("   pip install -r requirements.txt")
        return 1

if __name__ == "__main__":
    sys.exit(run_live_tests())
