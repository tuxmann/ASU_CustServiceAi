# Integration Tests

End-to-end integration tests for the Customer Service AI system.

## Overview

These tests verify that the frontend and backend work together correctly as an integrated system.

## Prerequisites

1. **Backend running** on `http://localhost:8000`
2. **Frontend running** on `http://localhost:3000`
3. **Environment variables** configured (see root `.env.example`)
4. **Python virtual environment** activated with all dependencies
5. **Node modules** installed in frontend

## Running Integration Tests

### Start Services

```bash
# Terminal 1: Start backend
cd packages/backend
source ../../venv/bin/activate
uvicorn src.api.main:app --reload --port 8000

# Terminal 2: Start frontend
cd packages/frontend
npm run dev

# Terminal 3: Run integration tests
cd tests/integration
pytest test_integration.py -v
```

### Using the Helper Script

```bash
# From project root
./scripts/run-integration-tests.sh
```

## Test Coverage

- **API Health Checks**: Backend endpoints accessible
- **CORS**: Frontend can make cross-origin requests
- **Chat Streaming**: SSE events flow correctly
- **Session Persistence**: Conversations saved and restored
- **Agent Routing**: Correct agent selection visible
- **Error Handling**: Graceful degradation

## Notes

- Tests use real HTTP requests (not mocked)
- Tests create temporary sessions (cleaned up after)
- Tests require both services running
- Some tests may be slow due to real LLM calls

