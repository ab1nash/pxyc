#!/bin/bash

# Environment Setup Script for Pxyc Frontend
# This script helps set up environment variables for testing
# Can be run from project root: ./scripts/setup-frontend-env.sh

set -e

# Get the directory where the script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Get the project root directory (parent of scripts/)
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Change to frontend directory
cd "$PROJECT_ROOT/frontend"

echo "🔧 Setting up environment variables for Pxyc Frontend..."
echo "Frontend Directory: $PROJECT_ROOT/frontend"
echo ""

# Check if .env already exists
if [ -f .env ]; then
    echo "⚠️  .env file already exists. Backing up to .env.backup"
    cp .env .env.backup
fi

# Copy env.example to .env
if [ -f env.example ]; then
    cp env.example .env
    echo "✅ Created .env file from env.example"
else
    echo "❌ env.example file not found. Creating basic .env file..."
    cat > .env << EOF
# Frontend Environment Variables
REACT_APP_FRONTEND_PORT=3001
REACT_APP_FRONTEND_URL=http://localhost:3001

# Backend Configuration
REACT_APP_BACKEND_PORT=8001
REACT_APP_BACKEND_URL=http://localhost:8001

# API Configuration
REACT_APP_API_URL=http://localhost:8001

# Development Configuration
GENERATE_SOURCEMAP=false
FAST_REFRESH=true

# Testing Configuration
CI=false
EOF
    echo "✅ Created basic .env file"
fi

# Check if ports are available
FRONTEND_PORT=$(grep REACT_APP_FRONTEND_PORT .env | cut -d'=' -f2)
BACKEND_PORT=$(grep REACT_APP_BACKEND_PORT .env | cut -d'=' -f2)

echo ""
echo "🔍 Checking port availability..."

# Check frontend port
if lsof -i :$FRONTEND_PORT > /dev/null 2>&1; then
    echo "⚠️  Port $FRONTEND_PORT is already in use. You may want to change REACT_APP_FRONTEND_PORT in .env"
else
    echo "✅ Port $FRONTEND_PORT is available for frontend"
fi

# Check backend port
if lsof -i :$BACKEND_PORT > /dev/null 2>&1; then
    echo "⚠️  Port $BACKEND_PORT is already in use. You may want to change REACT_APP_BACKEND_PORT in .env"
else
    echo "✅ Port $BACKEND_PORT is available for backend"
fi

echo ""
echo "📋 Environment variables configured:"
echo "   Frontend: http://localhost:$FRONTEND_PORT"
echo "   Backend:  http://localhost:$BACKEND_PORT"
echo ""
echo "🚀 You can now run:"
echo "   cd frontend && npm start                    # Start frontend"
echo "   ./scripts/run-e2e-tests.sh                  # Run E2E tests"
echo "   npm run test:e2e:docker                     # Run tests in Docker"
echo ""
echo "💡 To customize ports, edit the frontend/.env file"
