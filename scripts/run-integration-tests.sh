#!/bin/bash

# Run Integration Tests Script
# Starts services, runs tests, then stops services

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== Customer Service AI Integration Tests ===${NC}\n"

# Check if services are already running
BACKEND_RUNNING=false
FRONTEND_RUNNING=false

if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    BACKEND_RUNNING=true
    echo -e "${GREEN}✓ Backend already running${NC}"
else
    echo -e "${YELLOW}Backend not running, will start it...${NC}"
fi

if curl -s http://localhost:3000 > /dev/null 2>&1; then
    FRONTEND_RUNNING=true
    echo -e "${GREEN}✓ Frontend already running${NC}"
else
    echo -e "${YELLOW}Frontend not running, will start it...${NC}"
fi

# Start services if not running
STARTED_SERVICES=false
if [ "$BACKEND_RUNNING" = false ] || [ "$FRONTEND_RUNNING" = false ]; then
    echo -e "\n${GREEN}Starting services...${NC}"
    ./scripts/start-dev.sh
    STARTED_SERVICES=true
    echo -e "\n${YELLOW}Waiting for services to be ready...${NC}"
    sleep 5
fi

# Run integration tests
echo -e "\n${GREEN}Running integration tests...${NC}\n"
cd tests/integration
source ../../venv/bin/activate
pytest test_integration.py -v --tb=short
TEST_EXIT_CODE=$?
cd ../..

# Stop services if we started them
if [ "$STARTED_SERVICES" = true ]; then
    echo -e "\n${GREEN}Stopping services...${NC}"
    ./scripts/stop-dev.sh
fi

# Exit with test exit code
if [ $TEST_EXIT_CODE -eq 0 ]; then
    echo -e "\n${GREEN}✓ All integration tests passed!${NC}\n"
else
    echo -e "\n${RED}✗ Some integration tests failed${NC}\n"
fi

exit $TEST_EXIT_CODE

