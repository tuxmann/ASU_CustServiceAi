#!/bin/bash

# Start Development Services Script
# Starts both backend and frontend in development mode

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}=== Starting Customer Service AI Development Services ===${NC}\n"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${RED}Error: Virtual environment not found!${NC}"
    echo "Please run: python3 -m venv venv && source venv/bin/activate && pip install -r packages/backend/requirements.txt"
    exit 1
fi

# Check if node_modules exists
if [ ! -d "packages/frontend/node_modules" ]; then
    echo -e "${RED}Error: Frontend node_modules not found!${NC}"
    echo "Please run: cd packages/frontend && npm install"
    exit 1
fi

# Check if .env files exist
if [ ! -f "packages/backend/.env" ]; then
    echo -e "${YELLOW}Warning: packages/backend/.env not found${NC}"
    echo "Using .env.example as template..."
fi

# Create logs directory
mkdir -p logs

echo -e "${GREEN}Starting Backend (Port 8000)...${NC}"
# Start backend in background
cd packages/backend
source ../../venv/bin/activate
uvicorn src.api.main:app --reload --port 8000 > ../../logs/backend.log 2>&1 &
BACKEND_PID=$!
cd ../..

# Wait a moment for backend to start
sleep 2

echo -e "${GREEN}Starting Frontend (Port 3000)...${NC}"
# Start frontend in background
cd packages/frontend
npm run dev > ../../logs/frontend.log 2>&1 &
FRONTEND_PID=$!
cd ../..

# Wait a moment for frontend to start
sleep 3

echo -e "\n${GREEN}✓ Services started!${NC}\n"
echo "Backend:  http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
echo "Frontend: http://localhost:3000"
echo ""
echo "Logs:"
echo "  Backend:  logs/backend.log"
echo "  Frontend: logs/frontend.log"
echo ""
echo "To stop services:"
echo "  kill $BACKEND_PID $FRONTEND_PID"
echo "  Or run: ./scripts/stop-dev.sh"
echo ""
echo -e "${YELLOW}Services are running in background. Tail logs with:${NC}"
echo "  tail -f logs/backend.log"
echo "  tail -f logs/frontend.log"

# Save PIDs for stop script
echo "$BACKEND_PID" > .backend.pid
echo "$FRONTEND_PID" > .frontend.pid

