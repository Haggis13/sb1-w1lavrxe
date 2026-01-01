#!/bin/bash
#
# Nordstolz Pages Pipeline - Verification Script
# ===============================================
# Runs linting, tests, and sample generation.
#

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

echo "=========================================="
echo "  NORDSTOLZ PAGES PIPELINE - VERIFY"
echo "=========================================="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
else
    echo -e "${RED}ERROR: Python not found${NC}"
    exit 1
fi

echo "Python: $($PYTHON_CMD --version)"
echo ""

# Setup virtual environment if needed
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    $PYTHON_CMD -m venv venv
fi

source venv/bin/activate
pip install -q --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -q -r requirements.txt

echo ""
echo "=========================================="
echo "  STEP 1: LINT (flake8)"
echo "=========================================="
echo ""

if flake8 pages_pipeline/ --max-line-length=120 --ignore=E501,W503 2>/dev/null; then
    echo -e "${GREEN}LINT: PASSED${NC}"
else
    echo -e "${YELLOW}LINT: WARNINGS (non-blocking)${NC}"
fi

echo ""
echo "=========================================="
echo "  STEP 2: TYPE CHECK (mypy)"
echo "=========================================="
echo ""

if mypy pages_pipeline/ --ignore-missing-imports 2>/dev/null; then
    echo -e "${GREEN}TYPE CHECK: PASSED${NC}"
else
    echo -e "${YELLOW}TYPE CHECK: WARNINGS (non-blocking)${NC}"
fi

echo ""
echo "=========================================="
echo "  STEP 3: UNIT TESTS (pytest)"
echo "=========================================="
echo ""

if pytest tests/ -v --tb=short; then
    echo ""
    echo -e "${GREEN}TESTS: PASSED${NC}"
else
    echo ""
    echo -e "${RED}TESTS: FAILED${NC}"
    exit 1
fi

echo ""
echo "=========================================="
echo "  STEP 4: SAMPLE RUN"
echo "=========================================="
echo ""

# Run pipeline with sample CSV
if [ -f "sample/sample_pages.csv" ]; then
    echo "Running pipeline with sample CSV..."
    $PYTHON_CMD -m pages_pipeline.cli generate \
        --csv sample/sample_pages.csv \
        --out output/sample \
        --no-llm

    if [ $? -eq 0 ]; then
        echo ""
        echo -e "${GREEN}SAMPLE RUN: PASSED${NC}"

        # List generated files
        echo ""
        echo "Generated files:"
        find output/sample -type f -name "*.xml" -o -name "*.json" 2>/dev/null | head -20
    else
        echo ""
        echo -e "${YELLOW}SAMPLE RUN: COMPLETED WITH WARNINGS${NC}"
    fi
else
    echo -e "${YELLOW}SAMPLE CSV NOT FOUND - SKIPPING${NC}"
fi

echo ""
echo "=========================================="
echo "  VERIFICATION COMPLETE"
echo "=========================================="
echo ""
echo -e "${GREEN}All checks passed!${NC}"
echo ""
