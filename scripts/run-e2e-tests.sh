#!/bin/bash

# E2E Test Runner Script
# This script handles Node.js version requirements and runs Playwright tests
# Can be run from project root: ./scripts/run-e2e-tests.sh

set -e

# Get the directory where the script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Get the project root directory (parent of scripts/)
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Change to frontend directory
cd "$PROJECT_ROOT/frontend"

echo "🚀 Starting E2E Test Runner..."
echo "Project Root: $PROJECT_ROOT"
echo "Frontend Directory: $PROJECT_ROOT/frontend"
echo ""

# Check Node.js version
NODE_VERSION=$(node -v | cut -d'v' -f2 | cut -d'.' -f1)
REQUIRED_VERSION=18

if [ "$NODE_VERSION" -lt "$REQUIRED_VERSION" ]; then
    echo "❌ Node.js version $NODE_VERSION detected. Playwright requires Node.js $REQUIRED_VERSION or higher."
    echo "Please update Node.js to version $REQUIRED_VERSION or higher."
    echo ""
    echo "You can:"
    echo "1. Use nvm to install Node.js 18+: nvm install 18 && nvm use 18"
    echo "2. Download from https://nodejs.org/"
    echo "3. Use Docker to run tests (see Dockerfile in project root)"
    exit 1
fi

echo "✅ Node.js version $NODE_VERSION detected - compatible with Playwright"

# Check if Playwright is installed
if ! command -v npx &> /dev/null; then
    echo "❌ npx not found. Please ensure npm is installed."
    exit 1
fi

# Install Playwright browsers if not already installed
echo "🔧 Installing Playwright browsers..."
npx playwright install

# Get frontend URL from environment variables
FRONTEND_URL=${REACT_APP_FRONTEND_URL:-"http://localhost:${REACT_APP_FRONTEND_PORT:-3001}"}
FRONTEND_PORT=${REACT_APP_FRONTEND_PORT:-3001}

# Check if the app is running
echo "🔍 Checking if app is running on $FRONTEND_URL..."
if ! curl -s "$FRONTEND_URL" > /dev/null; then
    echo "⚠️  App not running on $FRONTEND_URL. Starting development server..."
    echo "This will start the app in the background. Press Ctrl+C to stop."
    PORT=$FRONTEND_PORT npm start &
    APP_PID=$!
    
    # Wait for app to start
    echo "⏳ Waiting for app to start..."
    for i in {1..30}; do
        if curl -s "$FRONTEND_URL" > /dev/null; then
            echo "✅ App is running!"
            break
        fi
        sleep 2
        echo "   Attempt $i/30..."
    done
    
    if ! curl -s "$FRONTEND_URL" > /dev/null; then
        echo "❌ Failed to start app. Please start it manually with 'PORT=$FRONTEND_PORT npm start'"
        exit 1
    fi
else
    echo "✅ App is already running!"
fi

# Run the tests
echo "🧪 Running E2E tests..."
echo ""

# Check if we should run in headed mode
if [ "$1" = "--headed" ]; then
    echo "Running tests in headed mode (browser will be visible)..."
    npm run test:e2e:headed
elif [ "$1" = "--ui" ]; then
    echo "Running tests in UI mode..."
    npm run test:e2e:ui
elif [ "$1" = "--debug" ]; then
    echo "Running tests in debug mode..."
    npm run test:e2e:debug
else
    echo "Running tests in headless mode..."
    npm run test:e2e
fi

# Clean up background process if we started it
if [ ! -z "$APP_PID" ]; then
    echo "🧹 Cleaning up background process..."
    kill $APP_PID 2>/dev/null || true
fi

echo ""
echo "✅ E2E tests completed!"
echo ""
echo "To view the test report, run: npm run test:e2e:report"
