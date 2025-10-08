#!/bin/bash

# Run All Tests Script
# This script runs all tests locally to simulate the CI pipeline

set -e

echo "🧪 Running All Tests for Pxyc Project"
echo "====================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    if [ $2 -eq 0 ]; then
        echo -e "${GREEN}✅ $1${NC}"
    else
        echo -e "${RED}❌ $1${NC}"
        return 1
    fi
}

print_section() {
    echo -e "${BLUE}🔍 $1${NC}"
}

# Check if we're in the right directory
if [ ! -f "package.json" ] || [ ! -f "backend/requirements.txt" ]; then
    echo -e "${RED}❌ Please run this script from the project root directory${NC}"
    exit 1
fi

# Function to run tests and capture exit code
run_test() {
    local test_name="$1"
    local test_command="$2"
    local test_dir="$3"
    
    echo ""
    print_section "Running $test_name"
    echo "Command: $test_command"
    echo "Directory: $test_dir"
    echo "----------------------------------------"
    
    cd "$test_dir"
    if eval "$test_command"; then
        print_status "$test_name completed successfully" 0
        cd - > /dev/null
        return 0
    else
        print_status "$test_name failed" 1
        cd - > /dev/null
        return 1
    fi
}

# Track overall success
OVERALL_SUCCESS=0

echo ""
print_section "Backend Tests"

# Backend Unit Tests
run_test "Backend Unit Tests" "python -m pytest tests/ -m unit -v" "backend" || OVERALL_SUCCESS=1

# Backend Integration Tests
run_test "Backend Integration Tests" "python -m pytest tests/ -m integration -v" "backend" || OVERALL_SUCCESS=1

# Backend API Tests
run_test "Backend API Tests" "python -m pytest tests/ -m api -v" "backend" || OVERALL_SUCCESS=1

# Backend Database Tests
run_test "Backend Database Tests" "python -m pytest tests/ -m database -v" "backend" || OVERALL_SUCCESS=1

# Safe Harbor Tests
run_test "Safe Harbor Unit Tests" "python -m pytest tests/test_safe_harbor_unit.py -v" "backend" || OVERALL_SUCCESS=1
run_test "Safe Harbor Functional Tests" "python -m pytest tests/test_safe_harbor_functional.py -v" "backend" || OVERALL_SUCCESS=1

echo ""
print_section "Frontend Tests"

# Frontend Unit Tests
run_test "Frontend Unit Tests" "npm test -- --coverage --watchAll=false" "frontend" || OVERALL_SUCCESS=1

echo ""
print_section "Code Quality Checks"

# Python Code Formatting
run_test "Python Code Formatting (Black)" "python -m black --check app/ tests/" "backend" || OVERALL_SUCCESS=1

# Python Import Sorting
run_test "Python Import Sorting (isort)" "python -m isort --check-only app/ tests/" "backend" || OVERALL_SUCCESS=1

# Python Linting
run_test "Python Linting (Flake8)" "python -m flake8 app/ tests/ --max-line-length=88 --extend-ignore=E203,W503" "backend" || OVERALL_SUCCESS=1

# Frontend Linting
run_test "Frontend Linting (ESLint)" "npm run lint" "frontend" || OVERALL_SUCCESS=1

echo ""
print_section "Build Tests"

# Backend Build Test
run_test "Backend Build Test" "python -c 'import main; print(\"Backend imports successfully\")'" "backend" || OVERALL_SUCCESS=1

# Frontend Build Test
run_test "Frontend Build Test" "npm run build" "frontend" || OVERALL_SUCCESS=1

echo ""
print_section "Integration Tests"

# Start backend server for integration tests
echo "Starting backend server for integration tests..."
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8001 &
BACKEND_PID=$!
cd ..

# Wait for backend to start
echo "Waiting for backend to start..."
sleep 10

# Test backend health
if curl -f http://localhost:8001/health 2>/dev/null; then
    print_status "Backend server is running" 0
    
    # Run live API tests
    run_test "Live API Tests" "python -m pytest tests/test_live_api.py -v" "backend" || OVERALL_SUCCESS=1
else
    print_status "Backend server failed to start" 1
    OVERALL_SUCCESS=1
fi

# Start frontend server for E2E tests
echo "Starting frontend server for E2E tests..."
cd frontend
npm start &
FRONTEND_PID=$!
cd ..

# Wait for frontend to start
echo "Waiting for frontend to start..."
sleep 30

# Test frontend health
if curl -f http://localhost:3001 2>/dev/null; then
    print_status "Frontend server is running" 0
    
    # Run E2E tests
    run_test "E2E Tests" "npm run test:e2e" "frontend" || OVERALL_SUCCESS=1
else
    print_status "Frontend server failed to start" 1
    OVERALL_SUCCESS=1
fi

# Cleanup: Kill background processes
echo ""
print_section "Cleaning up background processes"

if kill $BACKEND_PID 2>/dev/null; then
    print_status "Backend server stopped" 0
else
    print_warning "Backend server was not running"
fi

if kill $FRONTEND_PID 2>/dev/null; then
    print_status "Frontend server stopped" 0
else
    print_warning "Frontend server was not running"
fi

echo ""
echo "📊 Test Summary"
echo "==============="

if [ $OVERALL_SUCCESS -eq 0 ]; then
    echo -e "${GREEN}🎉 All tests passed successfully!${NC}"
    echo ""
    echo "Your code is ready for:"
    echo "✅ Commit and push to GitHub"
    echo "✅ Create a pull request"
    echo "✅ Deploy to production"
    exit 0
else
    echo -e "${RED}❌ Some tests failed. Please check the output above.${NC}"
    echo ""
    echo "Next steps:"
    echo "1. Fix the failing tests"
    echo "2. Run this script again to verify"
    echo "3. Only commit when all tests pass"
    exit 1
fi
