#!/usr/bin/env python3
"""
Scheduler Test runner
Runs both integration and end-to-end tests for scheduler functionality
"""
import subprocess
import sys
import os

def run_scheduler_tests():
    """Run scheduler tests"""
    print("🚀 Running Scheduler Tests...")
    print("=" * 50)
    
    # Change to backend directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Set test environment variables
    env = os.environ.copy()
    env.update({
        "DATABASE_URL": "sqlite:///./test_scheduler.db",
        "TESTING": "true"
    })
    
    # Run integration tests first (faster, no server required)
    print("📋 Running Integration Tests...")
    integration_cmd = [
        "python", "-m", "pytest",
        "tests/test_scheduler_integration.py",
        "-v",
        "--tb=short",
        "--cov=app.api.scheduler",
        "--cov-report=term-missing"
    ]
    
    try:
        result = subprocess.run(integration_cmd, env=env, check=True)
        print("✅ Integration tests passed!")
    except subprocess.CalledProcessError as e:
        print(f"❌ Integration tests failed with exit code {e.returncode}")
        return e.returncode
    except FileNotFoundError:
        print("❌ pytest not found. Please install dependencies:")
        print("   pip install -r requirements.txt")
        return 1
    
    # Run end-to-end tests (requires API server)
    print("\n🌐 Running End-to-End Tests...")
    print("Note: These tests require the API server to be running on localhost:8001")
    
    e2e_cmd = [
        "python", "-m", "pytest",
        "tests/test_scheduler_e2e.py",
        "-v",
        "--tb=short",
        "-m", "not performance"  # Skip performance tests by default
    ]
    
    try:
        result = subprocess.run(e2e_cmd, env=env, check=True)
        print("✅ End-to-end tests passed!")
    except subprocess.CalledProcessError as e:
        print(f"❌ End-to-end tests failed with exit code {e.returncode}")
        print("Make sure the API server is running: python main.py")
        return e.returncode
    
    print("\n🎉 All scheduler tests completed successfully!")
    return 0

def run_performance_tests():
    """Run scheduler performance tests"""
    print("🚀 Running Scheduler Performance Tests...")
    print("=" * 50)
    
    # Change to backend directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Set test environment variables
    env = os.environ.copy()
    env.update({
        "DATABASE_URL": "sqlite:///./test_scheduler.db",
        "TESTING": "true"
    })
    
    # Run performance tests
    perf_cmd = [
        "python", "-m", "pytest",
        "tests/test_scheduler_e2e.py",
        "-v",
        "--tb=short",
        "-m", "performance"
    ]
    
    try:
        result = subprocess.run(perf_cmd, env=env, check=True)
        print("✅ Performance tests passed!")
        return 0
    except subprocess.CalledProcessError as e:
        print(f"❌ Performance tests failed with exit code {e.returncode}")
        return e.returncode

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "performance":
        sys.exit(run_performance_tests())
    else:
        sys.exit(run_scheduler_tests())
