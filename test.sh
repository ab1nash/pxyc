#!/bin/bash
# Pxyc Unified Test Runner
# Run backend and/or frontend tests with coverage thresholds

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

# Defaults
RUN_BACKEND=true
RUN_FRONTEND=true
COVERAGE=80
TEST_LEVEL="all"

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --backend-only)
            RUN_FRONTEND=false
            shift
            ;;
        --frontend-only)
            RUN_BACKEND=false
            shift
            ;;
        --coverage)
            COVERAGE="$2"
            shift 2
            ;;
        --level)
            TEST_LEVEL="$2"
            shift 2
            ;;
        --help)
            echo -e "${CYAN}Pxyc Unified Test Runner${NC}"
            echo ""
            echo "Usage: ./test.sh [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  --backend-only            Run backend tests only"
            echo "  --frontend-only           Run frontend tests only"
            echo "  --coverage <80|85|100>    Set backend coverage threshold"
            echo "  --level <unit|integration|e2e|all>  Test level"
            echo "  --help                    Show this help"
            echo ""
            echo "Coverage Thresholds:"
            echo "  80%  - Development (minimum standard)"
            echo "  85%  - Beta Release (pre-production)"
            echo "  100% - Production (deployment ready)"
            echo ""
            echo "Examples:"
            echo "  ./test.sh                              # Run all tests (80% coverage)"
            echo "  ./test.sh --coverage 85                # Beta release check"
            echo "  ./test.sh --coverage 100               # Production ready check"
            echo "  ./test.sh --backend-only --level unit  # Backend unit tests only"
            echo "  ./test.sh --frontend-only              # Frontend tests only"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            echo "Use --help for usage information"
            exit 1
            ;;
    esac
done

# Get coverage badge color
get_coverage_badge() {
    local cov=$1
    if [ "$cov" -ge 100 ]; then
        echo "🎯"
    elif [ "$cov" -ge 85 ]; then
        echo "✅"
    elif [ "$cov" -ge 80 ]; then
        echo "⚠️"
    else
        echo "❌"
    fi
}

BADGE=$(get_coverage_badge $COVERAGE)

echo -e "${BLUE}╔══════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║              Pxyc Test Suite Runner                  ║${NC}"
echo -e "${BLUE}║                                                      ║${NC}"
echo -e "${BLUE}║  Coverage Threshold: ${COVERAGE}% ${BADGE}                         ║${NC}"
echo -e "${BLUE}║  Test Level: ${TEST_LEVEL}                                  ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════════════════╝${NC}"
echo ""

BACKEND_PASSED=false
FRONTEND_PASSED=false

# Run Backend Tests
if [ "$RUN_BACKEND" = true ]; then
    echo -e "${CYAN}═══════════════════════════════════════════════════${NC}"
    echo -e "${CYAN}║           BACKEND TESTS                         ║${NC}"
    echo -e "${CYAN}═══════════════════════════════════════════════════${NC}"
    echo ""
    
    cd backend
    if ./run_tests.sh --coverage "$COVERAGE" --level "$TEST_LEVEL"; then
        BACKEND_PASSED=true
        echo -e "${GREEN}✓ Backend tests passed${NC}"
    else
        echo -e "${RED}✗ Backend tests failed${NC}"
    fi
    cd ..
    echo ""
fi

# Run Frontend Tests
if [ "$RUN_FRONTEND" = true ]; then
    echo -e "${CYAN}═══════════════════════════════════════════════════${NC}"
    echo -e "${CYAN}║           FRONTEND TESTS                        ║${NC}"
    echo -e "${CYAN}═══════════════════════════════════════════════════${NC}"
    echo ""
    
    cd frontend
    if [ "$TEST_LEVEL" = "unit" ]; then
        FRONTEND_LEVEL="gates-only"
    elif [ "$TEST_LEVEL" = "integration" ]; then
        FRONTEND_LEVEL="smoke"
    else
        FRONTEND_LEVEL="$TEST_LEVEL"
    fi
    
    if ./run_tests.sh --level "$FRONTEND_LEVEL"; then
        FRONTEND_PASSED=true
        echo -e "${GREEN}✓ Frontend tests passed${NC}"
    else
        echo -e "${RED}✗ Frontend tests failed${NC}"
    fi
    cd ..
    echo ""
fi

# Final Summary
echo -e "${BLUE}╔══════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║              TEST SUMMARY                            ║${NC}"
echo -e "${BLUE}╠══════════════════════════════════════════════════════╣${NC}"

if [ "$RUN_BACKEND" = true ]; then
    if [ "$BACKEND_PASSED" = true ]; then
        echo -e "${BLUE}║  Backend:  ${GREEN}✓ PASSED                                 ${BLUE}║${NC}"
    else
        echo -e "${BLUE}║  Backend:  ${RED}✗ FAILED                                 ${BLUE}║${NC}"
    fi
fi

if [ "$RUN_FRONTEND" = true ]; then
    if [ "$FRONTEND_PASSED" = true ]; then
        echo -e "${BLUE}║  Frontend: ${GREEN}✓ PASSED                                 ${BLUE}║${NC}"
    else
        echo -e "${BLUE}║  Frontend: ${RED}✗ FAILED                                 ${BLUE}║${NC}"
    fi
fi

echo -e "${BLUE}╠══════════════════════════════════════════════════════╣${NC}"

# Overall status
if ([ "$RUN_BACKEND" = false ] || [ "$BACKEND_PASSED" = true ]) && \
   ([ "$RUN_FRONTEND" = false ] || [ "$FRONTEND_PASSED" = true ]); then
    echo -e "${BLUE}║  Overall:  ${GREEN}✓ ALL TESTS PASSED                      ${BLUE}║${NC}"
    echo -e "${BLUE}╚══════════════════════════════════════════════════════╝${NC}"
    
    # Coverage status message
    if [ "$COVERAGE" -ge 100 ]; then
        echo -e ""
        echo -e "${GREEN}🎯 Perfect coverage! Production ready.${NC}"
    elif [ "$COVERAGE" -ge 85 ]; then
        echo -e ""
        echo -e "${GREEN}✅ Beta ready with ${COVERAGE}% coverage threshold.${NC}"
    elif [ "$COVERAGE" -ge 80 ]; then
        echo -e ""
        echo -e "${YELLOW}⚠️  Development coverage (${COVERAGE}%). Consider 85% for beta.${NC}"
    fi
    
    exit 0
else
    echo -e "${BLUE}║  Overall:  ${RED}✗ TESTS FAILED                          ${BLUE}║${NC}"
    echo -e "${BLUE}╚══════════════════════════════════════════════════════╝${NC}"
    exit 1
fi

