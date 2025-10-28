# Development Workflow


## Local Development Setup


### Prerequisites

```bash
# System requirements
- Node.js 20+
- Python 3.11+
- npm 10+
- Git

# Check versions
node --version
python3 --version
npm --version
```


### Initial Setup

```bash
# Clone repository
git clone <repo-url>
cd CustServiceAi

# Install frontend dependencies (root + frontend package)
npm install

# Setup Python backend
cd packages/backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Copy environment templates
cp .env.example .env
cd ../frontend
cp .env.local.example .env.local

# Configure environment variables (edit .env files with API keys)
# OPENAI_API_KEY=your-key
# AWS_ACCESS_KEY_ID=your-key (optional)
# AWS_SECRET_ACCESS_KEY=your-key (optional)

# Ingest mock data (backend)
cd ../backend
python scripts/create_mock_docs.py
python scripts/ingest_data.py

# Verify ChromaDB populated
ls data/chroma_db/  # Should show collection data
```


### Development Commands

```bash
# Start all services (from root)
npm run dev

# This runs:
# - Backend: uvicorn src.api.main:app --reload --port 8000
# - Frontend: next dev --port 3000

# Start frontend only
cd packages/frontend
npm run dev

# Start backend only
cd packages/backend
source venv/bin/activate
uvicorn src.api.main:app --reload

# Run tests
npm run test              # All tests
npm run test:frontend     # Frontend tests only
npm run test:backend      # Backend tests only
npm run test:e2e          # E2E tests (Playwright)

# Linting and formatting
npm run lint              # Lint all code
npm run format            # Format with Prettier/black
```


## Environment Configuration


### Required Environment Variables

```bash
# Frontend (.env.local)
NEXT_PUBLIC_API_URL=http://localhost:8000

# Backend (.env)
OPENAI_API_KEY=sk-...
AWS_ACCESS_KEY_ID=AKIA...           # Optional: for Bedrock
AWS_SECRET_ACCESS_KEY=...           # Optional: for Bedrock
AWS_REGION=us-east-1                # Optional: for Bedrock
CHROMA_DB_PATH=./data/chroma_db
SESSIONS_PATH=./data/sessions
LOGS_PATH=./logs

# Shared (optional for production)
NODE_ENV=development
PYTHON_ENV=development
```



