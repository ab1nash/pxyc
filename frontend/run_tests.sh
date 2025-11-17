#!/bin/bash
# Hierarchical Frontend Test Runner with Gate Checks
# Similar structure to backend test runner

# Don't use set -e initially - we want to track failures and report at end
set +e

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
VERBOSE=false
FAILED=false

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
        --verbose)
            VERBOSE=true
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
            echo "  --verbose                Enable verbose output"
            echo "  --help                   Show this help message"
            echo ""
            echo "Examples:"
            echo "  ./run_tests.sh                        # Run gate tests only (fast)"
            echo "  ./run_tests.sh --level smoke          # Run gates + smoke tests"
            echo "  ./run_tests.sh --level e2e            # Run all E2E tests"
            echo "  ./run_tests.sh --level all --browsers chromium  # Full test suite"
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
echo -e "${BLUE}║     Pxyc Frontend Hierarchical Test Runner   ║${NC}"
echo -e "${BLUE}║     Level: ${TEST_LEVEL}                          ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════╝${NC}"
echo ""

# Change to frontend directory
cd "$(dirname "$0")"

# Build flags
HEADED_FLAG=""
if [ "$HEADED" = true ]; then
    HEADED_FLAG="--headed"
fi

VERBOSE_FLAG=""
if [ "$VERBOSE" = true ]; then
    VERBOSE_FLAG="--reporter=list"
fi

# Function to run playwright tests
run_playwright_tests() {
    local project=$1
    local description=$2
    
    echo -e "${YELLOW}► Running ${description}...${NC}"
    
    if npx playwright test --project="$project" $HEADED_FLAG $VERBOSE_FLAG; then
        echo -e "${GREEN}✓ ${description} passed${NC}"
        return 0
    else
        echo -e "${RED}✗ ${description} failed${NC}"
        echo -e "${RED}  Child tests will not run.${NC}"
        return 1
    fi
}

# Function to run tests by pattern
run_tests_by_pattern() {
    local pattern=$1
    local description=$2
    
    echo -e "${YELLOW}► Running ${description}...${NC}"
    
    if npx playwright test "$pattern" $HEADED_FLAG $VERBOSE_FLAG; then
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

# Level 1: Category Gates
if [ "$TEST_LEVEL" != "gates-only" ] || [ "$RUN_GATES" = true ]; then
    echo -e "${BLUE}═══ Level 1: Category Gate Tests ═══${NC}"
    
    # E2E Gate
    if [ "$TEST_LEVEL" = "e2e" ] || [ "$TEST_LEVEL" = "smoke" ] || [ "$TEST_LEVEL" = "all" ]; then
        if [ "$RUN_GATES" = true ]; then
            if ! run_playwright_tests "gate-l1-e2e" "E2E gate test"; then
                echo -e "${YELLOW}Skipping E2E tests due to gate failure${NC}"
                E2E_GATE_PASSED=false
            else
                E2E_GATE_PASSED=true
            fi
            echo ""
        else
            E2E_GATE_PASSED=true
        fi
    fi
    
    # Smoke Gate
    if [ "$TEST_LEVEL" = "smoke" ] || [ "$TEST_LEVEL" = "all" ]; then
        if [ "$RUN_GATES" = true ]; then
            if ! run_playwright_tests "gate-l2-smoke" "Smoke gate test"; then
                echo -e "${YELLOW}Skipping smoke tests due to gate failure${NC}"
                SMOKE_GATE_PASSED=false
            else
                SMOKE_GATE_PASSED=true
            fi
            echo ""
        else
            SMOKE_GATE_PASSED=true
        fi
    fi
fi

# Level 2: Feature Tests
if [ "$TEST_LEVEL" = "smoke" ] || [ "$TEST_LEVEL" = "e2e" ] || [ "$TEST_LEVEL" = "all" ]; then
    if [ "$E2E_GATE_PASSED" = true ] || [ "$RUN_GATES" = false ]; then
        echo -e "${BLUE}═══ Level 2: Feature Test Suites ═══${NC}"
        
        # Smoke tests (subset of E2E)
        if [ "$TEST_LEVEL" = "smoke" ] || [ "$TEST_LEVEL" = "all" ]; then
            if [ "$SMOKE_GATE_PASSED" = true ] || [ "$RUN_GATES" = false ]; then
                echo -e "${BLUE}═══ Running Smoke Tests ═══${NC}"
                
                # Run smoke tests (if they exist in smoke directory)
                if [ -d "tests/e2e/smoke" ] && [ "$(find tests/e2e/smoke -name '*.spec.js' ! -name 'gate.spec.js' | wc -l)" -gt 0 ]; then
                    if ! run_tests_by_pattern "tests/e2e/smoke/*.spec.js" "Smoke tests"; then
                        FAILED=true
                    fi
                fi
                echo ""
            fi
        fi
        
        # Full E2E tests
        if [ "$TEST_LEVEL" = "e2e" ] || [ "$TEST_LEVEL" = "all" ]; then
            echo -e "${BLUE}═══ Running E2E Test Suites ═══${NC}"
            
            # Determine which browser(s) to test
            if [ "$BROWSERS" = "all" ]; then
                BROWSER_LIST="chromium firefox webkit"
            else
                BROWSER_LIST="$BROWSERS"
            fi
            
            # Run E2E tests for each browser
            for browser in $BROWSER_LIST; do
                echo -e "${YELLOW}► Testing on ${browser}...${NC}"
                
                # Run specific E2E test files (excluding gates)
                E2E_TESTS=(
                    "tests/e2e/app.spec.js"
                    "tests/e2e/dashboard.spec.js"
                    "tests/e2e/navigation.spec.js"
                    "tests/e2e/patient-intake.spec.js"
                    "tests/e2e/scheduler.spec.js"
                    "tests/e2e/medical-coding.spec.js"
                    "tests/e2e/claims.spec.js"
                    "tests/e2e/integration.spec.js"
                )
                
                for test_file in "${E2E_TESTS[@]}"; do
                    if [ -f "$test_file" ]; then
                        if ! npx playwright test "$test_file" --project="$browser" $HEADED_FLAG $VERBOSE_FLAG; then
                            FAILED=true
                        fi
                    fi
                done
            done
            
            echo ""
        fi
    fi
fi

# Summary
echo -e "${BLUE}═══ Test Execution Summary ═══${NC}"

if [ "$TEST_LEVEL" = "gates-only" ]; then
    echo -e "${GREEN}✓ Gate tests completed${NC}"
    echo -e "Run with --level smoke or --level e2e for more comprehensive testing"
elif [ "$TEST_LEVEL" = "smoke" ]; then
    echo -e "${GREEN}✓ Smoke tests completed${NC}"
elif [ "$TEST_LEVEL" = "e2e" ] || [ "$TEST_LEVEL" = "all" ]; then
    echo -e "${GREEN}✓ E2E tests completed${NC}"
fi

# Show test results summary if available
if [ -f "test-results.json" ]; then
    echo ""
    echo -e "${BLUE}═══ Test Results Summary ═══${NC}"
    node -e "
const fs = require('fs');
try {
    const results = JSON.parse(fs.readFileSync('test-results.json', 'utf8'));
    const stats = { passed: 0, failed: 0, skipped: 0 };
    
    if (results.suites) {
        results.suites.forEach(suite => {
            if (suite.specs) {
                suite.specs.forEach(spec => {
                    if (spec.tests) {
                        spec.tests.forEach(test => {
                            if (test.status === 'expected') stats.passed++;
                            else if (test.status === 'unexpected') stats.failed++;
                            else stats.skipped++;
                        });
                    }
                });
            }
        });
    }
    
    const total = stats.passed + stats.failed + stats.skipped;
    console.log(\`Passed:  \${stats.passed}\`);
    console.log(\`Failed:  \${stats.failed}\`);
    console.log(\`Skipped: \${stats.skipped}\`);
    console.log(\`Total:   \${total}\`);
    
    if (stats.failed === 0 && total > 0) {
        console.log('\\nStatus: ✅ All tests passed');
    } else if (stats.failed > 0) {
        console.log('\\nStatus: ❌ Some tests failed');
    } else {
        console.log('\\nStatus: ⚠️  No tests executed');
    }
} catch (e) {
    console.log('Could not parse test results');
}
" || echo "Test results not available"
fi

echo ""
if [ "$FAILED" = true ]; then
    echo -e "${RED}╔════════════════════════════════════════════════╗${NC}"
    echo -e "${RED}║  ✗ Some tests failed                           ║${NC}"
    echo -e "${RED}╚════════════════════════════════════════════════╝${NC}"
    exit 1
else
    echo -e "${BLUE}╔════════════════════════════════════════════════╗${NC}"
    if [ "$TEST_LEVEL" = "gates-only" ]; then
        echo -e "${GREEN}║  ✓ Gate tests completed successfully         ║${NC}"
    else
        echo -e "${GREEN}║  ✓ Test execution completed                  ║${NC}"
    fi
    echo -e "${BLUE}╚════════════════════════════════════════════════╝${NC}"
fi
