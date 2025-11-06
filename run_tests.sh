#!/bin/bash
# Run all tests for the 3D Tileset Analysis Tool

echo "========================================"
echo "TileMetrics - Test Runner"
echo "========================================"
echo ""

# Check if pytest is installed
if ! command -v pytest &> /dev/null; then
    echo "Error: pytest is not installed"
    echo "Please install dependencies: pip install -r requirements.txt"
    exit 1
fi

# Run tests
echo "Running tests..."
echo ""

pytest tests/ -v --tb=short

TEST_EXIT_CODE=$?

echo ""
if [ $TEST_EXIT_CODE -eq 0 ]; then
    echo "✓ All tests passed!"
else
    echo "✗ Some tests failed. Exit code: $TEST_EXIT_CODE"
fi

exit $TEST_EXIT_CODE
