#!/bin/bash
# Frontend Hierarchical Test Runner
# Supports gate-based testing with configurable test levels

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default values
RUN_GATES=true
TEST_LEVEL="gates-only"
BROWSERS="chromium"
HEADED=false

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --skip-gates)
            RUN_GATES=false
            shift
            ;;
        --level)
            TEST_LEVEL="$2"
            shift 2
            ;;
        --browsers)
            BROWSERS="$2"
            shift 2
            ;;
        --headed)
            HEADED=true
            shift
            ;;
        --help)
            echo "Usage: ./run_tests.sh [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  --skip-gates             Skip gate tests"
            echo "  --level <gates-only|smoke|e2e|all>  Test level to run"
            echo "  --browsers <chromium|firefox|webkit|all>  Browsers to test"
            echo "  --headed                 Run tests in headed mode"
            echo "  --help                   Show this help message"
            echo ""
            echo "Examples:"
            echo "  ./run_tests.sh                        # Run gate tests only (fast)"
            echo "  ./run_tests.sh --level smoke          # Run gates + smoke tests"
            echo "  ./run_tests.sh --level e2e            # Run all E2E tests"
            echo "  ./run_tests.sh --level all --browsers all  # Full test suite"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            echo "Use --help for usage information"
            exit 1
            ;;
    esac
done

echo -e "${BLUE}╔════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     Turtle RCM Frontend Test Runner           ║${NC}"
echo -e "${BLUE}║     Level: ${TEST_LEVEL}                          ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════╝${NC}"
echo ""

# Change to frontend directory
cd "$(dirname "$0")"

# Build headed flag
HEADED_FLAG=""
if [ "$HEADED" = true ]; then
    HEADED_FLAG="--headed"
fi

# Function to run playwright tests
run_playwright_tests() {
    local project=$1
    local description=$2
    
    echo -e "${YELLOW}► Running ${description}...${NC}"
    
    if npx playwright test --project="$project" $HEADED_FLAG; then
        echo -e "${GREEN}✓ ${description} passed${NC}"
        return 0
    else
        echo -e "${RED}✗ ${description} failed${NC}"
        return 1
    fi
}

# Level 0: Root Gate Test
if [ "$RUN_GATES" = true ]; then
    echo -e "${BLUE}═══ Level 0: Root Health Check ═══${NC}"
    if ! run_playwright_tests "gate-l0" "Root gate test"; then
        echo -e "${RED}Root gate test failed. Cannot proceed.${NC}"
        exit 1
    fi
    echo ""
fi

# Level 1: E2E Gate Test
if [ "$TEST_LEVEL" != "gates-only" ] || [ "$RUN_GATES" = true ]; then
    if [ "$RUN_GATES" = true ]; then
        echo -e "${BLUE}═══ Level 1: E2E Gate Check ═══${NC}"
        if ! run_playwright_tests "gate-l1-e2e" "E2E gate test"; then
            echo -e "${YELLOW}E2E gate test failed. Skipping E2E tests.${NC}"
            exit 1
        fi
        echo ""
    fi
fi

# Level 2: Smoke Tests
if [ "$TEST_LEVEL" = "smoke" ] || [ "$TEST_LEVEL" = "e2e" ] || [ "$TEST_LEVEL" = "all" ]; then
    if [ "$RUN_GATES" = true ]; then
        echo -e "${BLUE}═══ Level 2: Smoke Gate Check ═══${NC}"
        if ! run_playwright_tests "gate-l2-smoke" "Smoke gate test"; then
            echo -e "${YELLOW}Smoke gate test failed. Skipping smoke tests.${NC}"
        else
            echo ""
        fi
    fi
fi

# Run full test suite based on level
if [ "$TEST_LEVEL" = "e2e" ] || [ "$TEST_LEVEL" = "all" ]; then
    echo -e "${BLUE}═══ Running Full E2E Test Suite ═══${NC}"
    
    if [ "$BROWSERS" = "all" ]; then
        BROWSER_LIST="chromium firefox webkit"
    else
        BROWSER_LIST="$BROWSERS"
    fi
    
    for browser in $BROWSER_LIST; do
        echo -e "${YELLOW}► Testing on $browser...${NC}"
        npx playwright test --project="$browser" $HEADED_FLAG
    done
    
    echo ""
    echo -e "${GREEN}╔════════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║  ✓ All E2E tests passed                       ║${NC}"
    echo -e "${GREEN}╚════════════════════════════════════════════════╝${NC}"
fi

# Show test results summary
if [ -f "test-results.json" ]; then
    echo ""
    echo -e "${BLUE}═══ Test Results Summary ═══${NC}"
    node -e "
const fs = require('fs');
try {
    const results = JSON.parse(fs.readFileSync('test-results.json', 'utf8'));
    const stats = results.suites.reduce((acc, suite) => {
        suite.specs.forEach(spec => {
            spec.tests.forEach(test => {
                if (test.status === 'expected') acc.passed++;
                else if (test.status === 'unexpected') acc.failed++;
                else acc.skipped++;
            });
        });
        return acc;
    }, { passed: 0, failed: 0, skipped: 0 });
    
    console.log(\`Passed:  \${stats.passed}\`);
    console.log(\`Failed:  \${stats.failed}\`);
    console.log(\`Skipped: \${stats.skipped}\`);
    console.log(\`Total:   \${stats.passed + stats.failed + stats.skipped}\`);
    
    if (stats.failed === 0) {
        console.log('\\nStatus: ✅ All tests passed');
    } else {
        console.log('\\nStatus: ❌ Some tests failed');
    }
} catch (e) {
    console.log('Could not parse test results');
}
" || echo "Test results not available"
fi

echo ""
echo -e "${BLUE}═══ Gate Tests Summary ═══${NC}"
echo -e "Gate tests provide fast feedback on system health."
echo -e "Run with --level e2e for comprehensive testing."

