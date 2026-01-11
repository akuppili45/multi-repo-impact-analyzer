#!/bin/bash
#
# Integration Test Runner
#
# Runs integration tests with different verbosity levels and options.

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}=================================${NC}"
echo -e "${BLUE}Multi-Repo Impact Analyzer${NC}"
echo -e "${BLUE}Integration Test Suite${NC}"
echo -e "${BLUE}=================================${NC}"
echo ""

# Check if virtual environment is activated
if [[ -z "$VIRTUAL_ENV" ]]; then
    echo -e "${YELLOW}⚠️  Virtual environment not activated${NC}"
    echo -e "${YELLOW}   Run: source venv/bin/activate${NC}"
    echo ""
    exit 1
fi

# Check if pytest is installed
if ! python -m pytest --version &> /dev/null; then
    echo -e "${RED}❌ pytest not installed${NC}"
    echo -e "${YELLOW}   Run: pip install -r requirements.txt${NC}"
    echo ""
    exit 1
fi

echo -e "${GREEN}✓ Virtual environment active${NC}"
echo -e "${GREEN}✓ pytest installed${NC}"
echo ""

# Parse command line arguments
VERBOSE=""
MARKERS=""
SPECIFIC_TEST=""

while [[ $# -gt 0 ]]; do
    case $1 in
        -v|--verbose)
            VERBOSE="-v"
            shift
            ;;
        -vv|--very-verbose)
            VERBOSE="-vv"
            shift
            ;;
        --scenario)
            MARKERS="-m scenario"
            shift
            ;;
        --quick)
            SPECIFIC_TEST="tests/test_scenarios.py::test_scenario_data_completeness"
            shift
            ;;
        --all)
            # Run all tests (default)
            shift
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            exit 1
            ;;
    esac
done

# Run tests
echo -e "${BLUE}Running integration tests...${NC}"
echo ""

if [[ -n "$SPECIFIC_TEST" ]]; then
    # Run specific test
    python -m pytest "$SPECIFIC_TEST" $VERBOSE
else
    # Run all integration tests
    python -m pytest tests/test_integration.py tests/test_scenarios.py $VERBOSE $MARKERS --tb=short
fi

EXIT_CODE=$?

echo ""
if [[ $EXIT_CODE -eq 0 ]]; then
    echo -e "${GREEN}=================================${NC}"
    echo -e "${GREEN}✓ All tests passed!${NC}"
    echo -e "${GREEN}=================================${NC}"
else
    echo -e "${RED}=================================${NC}"
    echo -e "${RED}❌ Some tests failed${NC}"
    echo -e "${RED}=================================${NC}"
    exit $EXIT_CODE
fi

echo ""
echo -e "${BLUE}Test Options:${NC}"
echo -e "  ${YELLOW}--verbose${NC}       More detailed output"
echo -e "  ${YELLOW}--very-verbose${NC}  Even more details"
echo -e "  ${YELLOW}--scenario${NC}      Run only scenario tests"
echo -e "  ${YELLOW}--quick${NC}         Quick smoke test"
echo -e "  ${YELLOW}--all${NC}           Run all tests (default)"
echo ""

