# Quick Start Guide: Multi-Agent LangGraph Workflow

This guide will help you get the multi-agent LangGraph workflow up and running.

## 🎯 Overview

The system uses:
- **LangGraph** for orchestration and state management
- **AWS Bedrock (Nova Micro)** for cost-effective query routing  
- **Three specialized agents** with different retrieval strategies:
  - **Policy Agent**: Pure CAG (Cached-Augmented Generation)
  - **Technical Agent**: Pure RAG (Retrieval-Augmented Generation)
  - **Billing Agent**: Hybrid RAG/CAG

## 📋 Prerequisites

You need:
1. **AWS Account** with Bedrock access
2. **OpenAI API key**
3. **Python 3.10+** and **Node.js 18+**

## 🚀 Setup Steps

### Step 1: Configure Environment

```bash
# Navigate to backend directory
cd packages/backend

# Copy the environment template
cp .env.example .env

# Edit .env and fill in your credentials:
# - AWS_ACCESS_KEY_ID
# - AWS_SECRET_ACCESS_KEY  
# - OPENAI_API_KEY
```

### Step 2: Install Dependencies

```bash
# Install Python dependencies
pip install -r requirements.txt

# Install frontend dependencies (optional, for full system)
cd ../..
npm install
```

### Step 3: Verify Environment Setup

```bash
# Run the environment check script
cd packages/backend
python setup_environment.py
```

This will verify:
- ✓ .env file exists
- ✓ AWS credentials are configured
- ✓ OpenAI API key is configured
- ✓ ChromaDB is set up
- ✓ API connections work

### Step 4: Run Data Ingestion

**Important:** You must populate ChromaDB with documents before the agents can work.

```bash
# From packages/backend directory
python scripts/ingest_data.py
```

This will:
- Load documents from `data/raw/` directories (policy, technical, billing)
- Generate embeddings using OpenAI
- Store them in ChromaDB collections
- Verify the collections are created

### Step 5: Start the Backend API

```bash
# Option 1: Direct uvicorn
cd packages/backend
uvicorn src.api.main:app --reload --port 8000

# Option 2: Using workspace script (from project root)
npm run dev:backend
```

You should see:
```
🚀 Starting Customer Service AI Backend API
API Documentation available at: http://localhost:8000/docs
✓ Session store initialized
✓ Routing analytics initialized
Initializing VectorStore...
  - Policy documents: 4
  - Technical documents: 10
  - Billing documents: 7
Initializing LangGraph Orchestrator...
✓ LangGraph orchestrator initialized with specialized agents
```

### Step 6: Test the System

#### Option A: Using the API Documentation (Swagger UI)

1. Open http://localhost:8000/docs
2. Try the `/api/v1/chat` endpoint
3. Send a test message like:
   ```json
   {
     "message": "What's your refund policy?",
     "session_id": "test-session-1"
   }
   ```

#### Option B: Using curl

```bash
# Test routing to Policy Agent
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is your refund policy?"}'

# Test routing to Technical Agent  
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How do I authenticate with your API?"}'

# Test routing to Billing Agent
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How much does the Pro plan cost?"}'
```

#### Option C: Start the Full Stack (Backend + Frontend)

```bash
# From project root
npm run dev
```

Then open http://localhost:3000 to use the chat interface.

## 🔍 Verification Checklist

After setup, verify these work:

- [ ] **Environment Check**: `python setup_environment.py` passes all checks
- [ ] **Data Ingestion**: ChromaDB has documents in all 3 collections
- [ ] **Backend Starts**: API starts without errors and shows orchestrator initialized
- [ ] **API Health**: http://localhost:8000/health returns `{"status": "healthy"}`
- [ ] **Routing Works**: Test queries get routed to correct agents
- [ ] **Streaming Works**: Responses stream token-by-token via SSE

## 🎓 Understanding the LangGraph Workflow

### State Graph Structure

```
START → analyze_query → route_to_agent → execute_agent → END
```

### State Schema

The `AgentState` tracks:
- `user_message`: Current query
- `conversation_history`: Full conversation context
- `selected_agent`: Routed agent (billing/technical/policy)
- `agent_response`: Generated response
- `routing_rationale`: Why this agent was chosen
- `routing_confidence`: Confidence score (0.0-1.0)
- `metadata`: Additional routing and agent metadata

### Agent Strategies

| Agent | Strategy | Retrieval Behavior | Use Case |
|-------|----------|-------------------|----------|
| **Policy** | Pure CAG | Load once at init, cache forever | Static policies |
| **Technical** | Pure RAG | Retrieve fresh every query | Dynamic docs |
| **Billing** | Hybrid | RAG first query, then CAG | Session context |

## 📊 Monitoring

View routing analytics:
```bash
# Check routing logs
tail -f packages/backend/logs/routing.jsonl

# View routing analytics via API
curl http://localhost:8000/api/v1/analytics/routing
```

## 🐛 Troubleshooting

### "AWS credentials not found"
- Check `.env` file has `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`
- Values should not be the placeholder text

### "ChromaDB collections empty"
- Run data ingestion: `python scripts/ingest_data.py`
- Check `data/raw/` has markdown files in policy/, technical/, billing/ subdirectories

### "Orchestrator not available - using placeholder mode"
- Check AWS credentials are valid
- Check OpenAI API key is valid
- Check ChromaDB has documents
- Look at startup logs for specific error

### "No module named 'dotenv'"
- Install python-dotenv: `pip install python-dotenv`
- Or reinstall requirements: `pip install -r requirements.txt`

## 📚 Additional Resources

- **Architecture**: See `docs/architecture.md`
- **PRD**: See `docs/prd.md`
- **API Docs**: http://localhost:8000/docs (when running)
- **Story Completion**: See `packages/backend/STORY_*.md` files

## 🎯 Next Steps

Once the system is running:

1. **Test all agent types** with different query types
2. **Check routing accuracy** via analytics
3. **Verify caching behavior** for Billing and Policy agents
4. **Test multi-turn conversations** with session IDs
5. **Monitor performance** via logs and analytics

---

**Need Help?** 
- Check logs in `packages/backend/logs/`
- Run `python setup_environment.py` to diagnose issues
- Verify all environment variables in `.env`

