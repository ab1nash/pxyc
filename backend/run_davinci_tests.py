#!/usr/bin/env python3
"""
Test runner for Da Vinci FHIR Workflows (Phase 3 & 4)
Runs all tests for:
- Phase 3: PAS, CRD, DTR (Prior Authorization workflows)
- Phase 4: Patient Access, Provider Access, Payer-to-Payer APIs
"""
import subprocess
import sys
import os


def run_tests():
    """Run all Da Vinci FHIR workflow tests"""
    print("🚀 Running Da Vinci FHIR Workflow Tests (Phase 3 & 4)")
    print("=" * 70)
    
    # Change to backend directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Set test environment variables
    env = os.environ.copy()
    env.update({
        "DATABASE_URL": "sqlite:///./test_davinci.db",
        "TESTING": "true"
    })
    
    # Test files to run
    test_files = [
        # Phase 3: Prior Authorization Workflows
        "tests/fhir/test_smart_auth.py",
        "tests/fhir/test_pas_service.py",
        "tests/fhir/test_crd_service.py",
        "tests/fhir/test_dtr_service.py",
        
        # Phase 4: CMS APIs
        "tests/fhir/test_patient_access_api.py",
        "tests/fhir/test_provider_access_api.py",
        "tests/fhir/test_payer_to_payer_api.py",
        
        # FHIR Builders
        "tests/fhir/builders/test_bundle_builder.py",
        "tests/fhir/builders/test_patient_builder.py",
    ]
    
    print("\n📋 Test Suite:")
    print("  Phase 3: SMART Auth, PAS, CRD, DTR")
    print("  Phase 4: Patient Access, Provider Access, Payer-to-Payer")
    print("  FHIR Builders")
    print()
    
    # Run pytest with all test files
    cmd = [
        "python", "-m", "pytest",
        *test_files,
        "-v",
        "--tb=short",
        "--color=yes"
    ]
    
    try:
        result = subprocess.run(cmd, env=env, check=True)
        print("\n" + "=" * 70)
        print("✅ All Da Vinci FHIR tests passed!")
        print("=" * 70)
        return 0
    except subprocess.CalledProcessError as e:
        print("\n" + "=" * 70)
        print(f"❌ Tests failed with exit code {e.returncode}")
        print("=" * 70)
        return e.returncode
    except FileNotFoundError:
        print("❌ pytest not found. Please install dependencies:")
        print("   pip install -r requirements.txt")
        return 1


def run_with_coverage():
    """Run tests with coverage report"""
    print("🚀 Running Da Vinci Tests with Coverage Report")
    print("=" * 70)
    
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    env = os.environ.copy()
    env.update({
        "DATABASE_URL": "sqlite:///./test_davinci.db",
        "TESTING": "true"
    })
    
    cmd = [
        "python", "-m", "pytest",
        "tests/fhir/",
        "-v",
        "--tb=short",
        "--cov=app.services",
        "--cov=app.api",
        "--cov=app.fhir",
        "--cov-report=term-missing",
        "--cov-report=html:coverage_davinci",
        "--color=yes"
    ]
    
    try:
        subprocess.run(cmd, env=env, check=True)
        print("\n✅ Coverage report generated in coverage_davinci/")
        return 0
    except subprocess.CalledProcessError as e:
        return e.returncode


if __name__ == "__main__":
    # Check for coverage flag
    if "--coverage" in sys.argv or "-c" in sys.argv:
        sys.exit(run_with_coverage())
    else:
        sys.exit(run_tests())

