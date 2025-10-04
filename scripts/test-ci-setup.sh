#!/bin/bash

# Test CI Setup Script
# This script helps verify that the CI pipeline will work correctly
# Can be run from project root: ./scripts/test-ci-setup.sh

set -e

# Get the directory where the script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Get the project root directory (parent of scripts/)
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Change to project root
cd "$PROJECT_ROOT"

echo "🚀 Testing CI Setup for Pxyc Project"
echo "====================================="
echo "Project Root: $PROJECT_ROOT"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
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

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

# Check if we're in the right directory
if [ ! -f "package.json" ] || [ ! -f "backend/requirements.txt" ]; then
    echo -e "${RED}❌ Please run this script from the project root directory${NC}"
    exit 1
fi

echo ""
echo "📋 Checking Prerequisites..."

# Check Python
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
    if [ "$(echo "$PYTHON_VERSION >= 3.10" | bc -l)" -eq 1 ]; then
        print_status "Python $PYTHON_VERSION is installed" 0
    else
        print_warning "Python $PYTHON_VERSION found, but 3.10+ is recommended"
    fi
else
    print_status "Python 3.10+ is installed" 1
fi

# Check Node.js
if command -v node &> /dev/null; then
    NODE_VERSION=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
    if [ "$NODE_VERSION" -ge 18 ]; then
        print_status "Node.js $(node --version) is installed" 0
    else
        print_warning "Node.js $(node --version) found, but 18+ is recommended"
    fi
else
    print_status "Node.js 18+ is installed" 1
fi

# Check if virtual environment exists
if [ -d "backend/venv" ]; then
    print_status "Python virtual environment exists" 0
else
    print_warning "Python virtual environment not found. Run: cd backend && python -m venv venv"
fi

echo ""
echo "🔧 Testing Backend Setup..."

# Test backend dependencies
cd "$PROJECT_ROOT/backend"
if [ -f "requirements.txt" ]; then
    print_status "Backend requirements.txt exists" 0
else
    print_status "Backend requirements.txt exists" 1
fi

# Test if we can import the main module
if python3 -c "import main" 2>/dev/null; then
    print_status "Backend main module can be imported" 0
else
    print_warning "Backend main module import failed. Check dependencies."
fi

# Test pytest
if python3 -c "import pytest" 2>/dev/null; then
    print_status "Pytest is available" 0
else
    print_warning "Pytest not found. Install with: pip install pytest"
fi

cd "$PROJECT_ROOT"

echo ""
echo "🎨 Testing Frontend Setup..."

# Test frontend dependencies
if [ -f "frontend/package.json" ]; then
    print_status "Frontend package.json exists" 0
else
    print_status "Frontend package.json exists" 1
fi

# Test if node_modules exists
if [ -d "frontend/node_modules" ]; then
    print_status "Frontend dependencies are installed" 0
else
    print_warning "Frontend dependencies not installed. Run: cd frontend && npm install"
fi

# Test if we can build the frontend
cd "$PROJECT_ROOT/frontend"
if npm run build --silent 2>/dev/null; then
    print_status "Frontend can be built successfully" 0
else
    print_warning "Frontend build failed. Check for errors above."
fi

cd "$PROJECT_ROOT"

echo ""
echo "🧪 Testing Test Infrastructure..."

# Check if test files exist
if [ -f "backend/tests/test_api_connection.py" ]; then
    print_status "Backend test files exist" 0
else
    print_warning "Backend test files not found"
fi

if [ -f "frontend/tests/e2e/app.spec.js" ]; then
    print_status "Frontend E2E test files exist" 0
else
    print_warning "Frontend E2E test files not found"
fi

# Check Playwright
cd "$PROJECT_ROOT/frontend"
if npx playwright --version 2>/dev/null; then
    print_status "Playwright is available" 0
else
    print_warning "Playwright not found. Install with: npx playwright install"
fi

cd "$PROJECT_ROOT"

echo ""
echo "🔍 Testing Database Setup..."

# Check if database file exists
if [ -f "backend/pxyc.db" ]; then
    print_status "Database file exists" 0
else
    print_warning "Database file not found. Run: cd backend && python -c 'from app.database import create_tables; create_tables()'"
fi

echo ""
echo "🌐 Testing Service Startup..."

# Test if we can start the backend (briefly)
cd "$PROJECT_ROOT/backend"
timeout 10s python3 -m uvicorn main:app --host 0.0.0.0 --port 8001 &
BACKEND_PID=$!
sleep 5

if curl -f http://localhost:8001/health 2>/dev/null; then
    print_status "Backend can start and respond to health checks" 0
else
    print_warning "Backend health check failed. Check for errors above."
fi

# Kill the backend process
kill $BACKEND_PID 2>/dev/null || true
cd "$PROJECT_ROOT"

echo ""
echo "📊 CI Setup Summary"
echo "==================="

# Count test files
BACKEND_TESTS=$(find backend/tests -name "test_*.py" 2>/dev/null | wc -l)
FRONTEND_TESTS=$(find frontend/tests -name "*.spec.js" 2>/dev/null | wc -l)

echo "Backend test files: $BACKEND_TESTS"
echo "Frontend test files: $FRONTEND_TESTS"

# Check workflow files
WORKFLOW_FILES=$(find .github/workflows -name "*.yml" 2>/dev/null | wc -l)
echo "GitHub workflow files: $WORKFLOW_FILES"

echo ""
echo "🎯 Next Steps:"
echo "1. Install missing dependencies if any warnings appeared"
echo "2. Run 'cd backend && python -m pytest tests/ -v' to test backend"
echo "3. Run 'cd frontend && npm test' to test frontend"
echo "4. Run 'cd frontend && npm run test:e2e' to test E2E"
echo "5. Push to GitHub to trigger the CI pipeline"

echo ""
echo "✨ CI Setup Test Complete!"
