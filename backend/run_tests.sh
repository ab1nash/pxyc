#!/bin/bash
# Hierarchical Test Runner with Gate Checks
# Supports coverage thresholds: 85% (beta) and 100% (production)

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default values
COVERAGE_THRESHOLD=80
RUN_GATES=true
TEST_LEVEL="all"
VERBOSE=false
FAIL_ON_COVERAGE=true

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --coverage)
            COVERAGE_THRESHOLD="$2"
            shift 2
            ;;
        --skip-gates)
            RUN_GATES=false
            shift
            ;;
        --level)
            TEST_LEVEL="$2"
            shift 2
            ;;
        --verbose)
            VERBOSE=true
            shift
            ;;
        --no-fail-coverage)
            FAIL_ON_COVERAGE=false
            shift
            ;;
        --help)
            echo "Usage: ./run_tests.sh [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  --coverage <80|85|100>   Set coverage threshold (default: 80)"
            echo "  --skip-gates             Skip gate tests"
            echo "  --level <unit|integration|e2e|all>  Run specific test level"
            echo "  --verbose                Enable verbose output"
            echo "  --no-fail-coverage       Don't fail on coverage below threshold"
            echo "  --help                   Show this help message"
            echo ""
            echo "Examples:"
            echo "  ./run_tests.sh --coverage 85          # Beta release (85% coverage)"
            echo "  ./run_tests.sh --coverage 100         # Production release (100% coverage)"
            echo "  ./run_tests.sh --level unit           # Run only unit tests"
            echo "  ./run_tests.sh --skip-gates --level integration"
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
echo -e "${BLUE}║     Pxyc Hierarchical Test Runner             ║${NC}"
echo -e "${BLUE}║     Coverage Threshold: ${COVERAGE_THRESHOLD}%                    ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════╝${NC}"
echo ""

# Change to backend directory
cd "$(dirname "$0")"

# Function to run gate tests
run_gate_tests() {
    local gate_level=$1
    local description=$2
    
    echo -e "${YELLOW}► Running ${description}...${NC}"
    
    if pytest -m "$gate_level" -v --tb=short --disable-warnings; then
        echo -e "${GREEN}✓ ${description} passed${NC}"
        return 0
    else
        echo -e "${RED}✗ ${description} failed${NC}"
        echo -e "${RED}  Child tests will not run.${NC}"
        return 1
    fi
}

# Function to run tests with coverage
run_tests_with_coverage() {
    local marker=$1
    local description=$2
    
    echo -e "${YELLOW}► Running ${description}...${NC}"
    
    if [ "$FAIL_ON_COVERAGE" = true ]; then
        pytest -m "$marker" -v --cov=app --cov-report=term-missing \
            --cov-report=html:htmlcov --cov-report=json:coverage.json \
            --cov-fail-under="$COVERAGE_THRESHOLD" --tb=short --disable-warnings
        
        if [ $? -eq 0 ]; then
            echo -e "${GREEN}✓ ${description} passed with ${COVERAGE_THRESHOLD}% coverage${NC}"
            return 0
        else
            echo -e "${RED}✗ ${description} failed or coverage below ${COVERAGE_THRESHOLD}%${NC}"
            return 1
        fi
    else
        pytest -m "$marker" -v --cov=app --cov-report=term-missing \
            --cov-report=html:htmlcov --cov-report=json:coverage.json \
            --tb=short --disable-warnings
        
        if [ $? -eq 0 ]; then
            echo -e "${GREEN}✓ ${description} passed (coverage check skipped)${NC}"
            return 0
        else
            echo -e "${RED}✗ ${description} failed${NC}"
            return 1
        fi
    fi
}

# Level 0: Root Gate Test
if [ "$RUN_GATES" = true ]; then
    echo -e "${BLUE}═══ Level 0: Root Health Check ═══${NC}"
    if ! run_gate_tests "gate_l0" "Root gate test"; then
        exit 1
    fi
    echo ""
fi

# Run tests based on level
if [ "$TEST_LEVEL" = "unit" ] || [ "$TEST_LEVEL" = "all" ]; then
    echo -e "${BLUE}═══ Level 1: Unit Tests ═══${NC}"
    
    if [ "$RUN_GATES" = true ]; then
        if ! run_gate_tests "gate_l1 and unit" "Unit tests gate"; then
            echo -e "${YELLOW}Skipping unit tests due to gate failure${NC}"
        else
            echo ""
            echo -e "${BLUE}═══ Level 2: Unit Test Suites ═══${NC}"
            
            # Run gate tests for each subcategory
            if [ "$RUN_GATES" = true ]; then
                run_gate_tests "gate_l2 and unit" "Unit subcategory gates" || true
                echo ""
            fi
            
            # Run all unit tests
            run_tests_with_coverage "unit and not gate" "Unit tests"
        fi
    else
        run_tests_with_coverage "unit and not gate" "Unit tests"
    fi
    echo ""
fi

if [ "$TEST_LEVEL" = "integration" ] || [ "$TEST_LEVEL" = "all" ]; then
    echo -e "${BLUE}═══ Level 1: Integration Tests ═══${NC}"
    
    if [ "$RUN_GATES" = true ]; then
        if ! run_gate_tests "gate_l1 and integration" "Integration tests gate"; then
            echo -e "${YELLOW}Skipping integration tests due to gate failure${NC}"
        else
            echo ""
            run_tests_with_coverage "integration and not gate" "Integration tests"
        fi
    else
        run_tests_with_coverage "integration and not gate" "Integration tests"
    fi
    echo ""
fi

if [ "$TEST_LEVEL" = "e2e" ] || [ "$TEST_LEVEL" = "all" ]; then
    echo -e "${BLUE}═══ Level 1: E2E Tests ═══${NC}"
    
    if [ "$RUN_GATES" = true ]; then
        if ! run_gate_tests "gate_l1 and e2e" "E2E tests gate"; then
            echo -e "${YELLOW}Skipping E2E tests due to gate failure${NC}"
        else
            echo ""
            run_tests_with_coverage "e2e and not gate" "E2E tests"
        fi
    else
        run_tests_with_coverage "e2e and not gate" "E2E tests"
    fi
    echo ""
fi

# Run all existing tests if level is "all"
if [ "$TEST_LEVEL" = "all" ]; then
    echo -e "${BLUE}═══ Running All Tests ═══${NC}"
    
    if [ "$FAIL_ON_COVERAGE" = true ]; then
        pytest tests/ -v --cov=app --cov-report=term-missing \
            --cov-report=html:htmlcov --cov-report=json:coverage.json \
            --cov-fail-under="$COVERAGE_THRESHOLD" --tb=short --disable-warnings
        
        if [ $? -eq 0 ]; then
            echo ""
            echo -e "${GREEN}╔════════════════════════════════════════════════╗${NC}"
            echo -e "${GREEN}║  ✓ All tests passed with ${COVERAGE_THRESHOLD}% coverage      ║${NC}"
            echo -e "${GREEN}╚════════════════════════════════════════════════╝${NC}"
        else
            echo ""
            echo -e "${RED}╔════════════════════════════════════════════════╗${NC}"
            echo -e "${RED}║  ✗ Tests failed or coverage below ${COVERAGE_THRESHOLD}%        ║${NC}"
            echo -e "${RED}╚════════════════════════════════════════════════╝${NC}"
            exit 1
        fi
    else
        pytest tests/ -v --cov=app --cov-report=term-missing \
            --cov-report=html:htmlcov --cov-report=json:coverage.json \
            --tb=short --disable-warnings
        
        if [ $? -eq 0 ]; then
            echo ""
            echo -e "${GREEN}╔════════════════════════════════════════════════╗${NC}"
            echo -e "${GREEN}║  ✓ All tests passed (coverage check skipped)  ║${NC}"
            echo -e "${GREEN}╚════════════════════════════════════════════════╝${NC}"
        else
            echo ""
            echo -e "${RED}╔════════════════════════════════════════════════╗${NC}"
            echo -e "${RED}║  ✗ Tests failed                                ║${NC}"
            echo -e "${RED}╚════════════════════════════════════════════════╝${NC}"
            exit 1
        fi
    fi
fi

# Display coverage summary
if [ -f "coverage.json" ]; then
    echo ""
    echo -e "${BLUE}═══ Coverage Summary ═══${NC}"
    python3 -c "
import json
with open('coverage.json') as f:
    data = json.load(f)
    coverage = data['totals']['percent_covered']
    print(f'Total Coverage: {coverage:.2f}%')
    if coverage >= 100:
        print('Status: 🎯 Perfect Coverage')
    elif coverage >= 85:
        print('Status: ✅ Beta Ready (85%+)')
    elif coverage >= 80:
        print('Status: ⚠️  Development (80%+)')
    else:
        print('Status: ❌ Below Threshold')
"
fi

