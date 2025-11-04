# Manual Testing Guide

Quick reference for manually testing the integrated frontend-backend system.

---

## 🚀 Quick Start

### 1. Start Services

```bash
# From project root
./scripts/start-dev.sh
```

**Expected Output:**
```
=== Starting Customer Service AI Development Services ===

Starting Backend (Port 8000)...
Starting Frontend (Port 3000)...

✓ Services started!

Backend:  http://localhost:8000
API Docs: http://localhost:8000/docs
Frontend: http://localhost:3000
```

### 2. Verify Services

Open in browser:
- **Frontend:** http://localhost:3000
- **Backend API Docs:** http://localhost:8000/docs
- **Backend Health:** http://localhost:8000/health

---

## 📝 Test Scenarios

### Test 1: Health Check ✅

**Endpoint:** `GET http://localhost:8000/health`

**Expected Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-11-03T...",
  "version": "1.0.0",
  "service": "customer-service-ai"
}
```

**Browser Test:**
```bash
curl http://localhost:8000/health | python3 -m json.tool
```

---

### Test 2: Frontend Loads ✅

**URL:** http://localhost:3000

**Expected:**
- ✅ Page loads without errors
- ✅ Welcome message displays
- ✅ Three example queries visible:
  - "What are your pricing plans?" (Billing)
  - "How do I reset my password?" (Technical)
  - "What is your refund policy?" (Policy)
- ✅ Input field with "Ask me anything..." placeholder
- ✅ Send button (disabled when empty)

**Check Console:**
- ❌ No errors in browser console (F12 → Console)

---

### Test 3: Billing Query (Hybrid RAG/CAG) 🤖

**Query:** "What are your pricing plans?"

**Expected Flow:**
1. **Routing Event:**
   - Badge appears: "🤖 Billing Agent"
   - Routing indicator shows confidence

2. **Streaming Response:**
   - Tokens appear one by one (typewriter effect)
   - Response about pricing plans (Basic, Pro, Enterprise)

3. **Complete Event:**
   - Final response fully displayed
   - Session ID saved
   - Sources listed (e.g., "pricing-plans.md")

**Verify:**
- ✅ Response is relevant to pricing
- ✅ Agent badge shows "Billing"
- ✅ Streaming is smooth
- ✅ Session persists (check localStorage: F12 → Application → Local Storage)

**Second Query (Test Caching):**
- Ask: "Tell me more about the Pro plan"
- **Expected:** Faster response (from cache)

---

### Test 4: Technical Query (Pure RAG) 🔧

**Query:** "How do I authenticate with the API?"

**Expected Flow:**
1. **Routing Event:**
   - Badge appears: "🔧 Technical Agent"

2. **Streaming Response:**
   - Response about API authentication
   - Fresh retrieval from ChromaDB

3. **Complete Event:**
   - Sources listed (e.g., "api-documentation.md")

**Verify:**
- ✅ Response is technical/API-focused
- ✅ Agent badge shows "Technical"
- ✅ Different agent than previous query

**Follow-up Query:**
- Ask: "What are the rate limits?"
- **Expected:** Each query performs fresh retrieval

---

### Test 5: Policy Query (Pure CAG) 📋

**Query:** "What is your refund policy?"

**Expected Flow:**
1. **Routing Event:**
   - Badge appears: "📋 Policy Agent"

2. **Streaming Response:**
   - Response about refund policy
   - Uses cached policy documents

3. **Complete Event:**
   - Sources: "refund-policy.md"
   - Response cites specific policy sections

**Verify:**
- ✅ Response is policy-related
- ✅ Agent badge shows "Policy"
- ✅ Fast response (from cache)

---

### Test 6: Session Persistence 💾

**Steps:**
1. Ask any question (e.g., "What are your pricing plans?")
2. Wait for response
3. **Refresh the page** (F5 or Cmd+R)

**Expected:**
- ✅ Conversation history appears after refresh
- ✅ Previous messages still visible
- ✅ Session ID unchanged (check localStorage)
- ✅ Can continue conversation

**Verify:**
- Check backend: `ls data/sessions/` - session JSON file exists
- Check frontend: localStorage has `chat_session_id`

---

### Test 7: New Chat Button 🆕

**Steps:**
1. Have an existing conversation
2. Click "New Chat" button (top-right)

**Expected:**
- ✅ Conversation clears
- ✅ Welcome message reappears
- ✅ New session ID generated
- ✅ localStorage updated with new session ID

---

### Test 8: Error Handling ⚠️

#### Test 8a: Backend Offline

**Steps:**
1. Stop backend: `./scripts/stop-dev.sh` (or kill backend process)
2. Try to send a message

**Expected:**
- ✅ Error message in chat: "Unable to connect to server"
- ❌ No page crash
- ✅ Retry option available

#### Test 8b: Empty Message

**Steps:**
1. Try to send empty message

**Expected:**
- ✅ Send button is disabled
- ❌ Cannot submit empty message

#### Test 8c: Very Long Message

**Steps:**
1. Type more than 2000 characters

**Expected:**
- ✅ Character counter shows: "2000/2000"
- ✅ Warning appears
- ❌ Cannot exceed limit

---

### Test 9: Analytics Endpoint 📊

**Endpoint:** `GET http://localhost:8000/api/v1/analytics/routing`

**Browser Test:**
```bash
curl http://localhost:8000/api/v1/analytics/routing | python3 -m json.tool
```

**Expected Response:**
```json
{
  "total_queries": 5,
  "queries_by_agent": {
    "billing": 2,
    "technical": 2,
    "policy": 1
  },
  "average_confidence": {
    "billing": 0.95,
    "technical": 0.88,
    "policy": 0.92
  },
  "average_response_time_ms": 1250.5,
  "date_range": {
    "start": "2025-10-27T...",
    "end": "2025-11-03T..."
  }
}
```

**Verify:**
- ✅ Query counts match your test queries
- ✅ All agents represented
- ✅ Confidence scores reasonable (0.7-1.0)

---

### Test 10: Session Management API 📁

#### List All Sessions

```bash
curl http://localhost:8000/api/v1/sessions | python3 -m json.tool
```

**Expected:**
```json
[
  {
    "session_id": "550e8400-e29b-41d4-a716-446655440000",
    "created_at": "2025-11-03T...",
    "updated_at": "2025-11-03T...",
    "message_count": 4
  }
]
```

#### Get Session Details

```bash
# Replace SESSION_ID with actual ID from list
curl http://localhost:8000/api/v1/sessions/SESSION_ID | python3 -m json.tool
```

**Expected:**
```json
{
  "session_id": "550e8400-...",
  "created_at": "2025-11-03T...",
  "updated_at": "2025-11-03T...",
  "conversation_history": [
    {
      "role": "user",
      "content": "What are your pricing plans?",
      "timestamp": "..."
    },
    {
      "role": "assistant",
      "content": "We offer three pricing plans...",
      "timestamp": "...",
      "metadata": {
        "agent": "billing",
        "sources": ["pricing-plans.md"]
      }
    }
  ]
}
```

---

## 🔍 Debugging Tips

### Check Backend Logs

```bash
# Real-time logs
tail -f logs/backend.log

# Search for errors
grep ERROR logs/backend.log
```

### Check Frontend Logs

```bash
# Real-time logs
tail -f logs/frontend.log

# Browser console (F12)
```

### Check Session Files

```bash
# List all sessions
ls -lh data/sessions/

# View session content
cat data/sessions/SESSION_ID.json | python3 -m json.tool
```

### Check Analytics Logs

```bash
# List log files
ls -lh logs/routing-*.jsonl

# View today's routing events
cat logs/routing-$(date +%Y-%m-%d).jsonl | python3 -m json.tool
```

### Check ChromaDB

```bash
# Check database files
ls -lh data/chroma_db/
```

---

## 🛑 Stop Services

```bash
./scripts/stop-dev.sh
```

**Expected:**
```
Stopping development services...
Stopping backend (PID: 12345)...
Stopping frontend (PID: 12346)...
Cleaning up any remaining processes on ports 8000 and 3000...
✓ Services stopped
```

---

## ✅ Acceptance Checklist

After testing, verify:

- [ ] Backend health check returns 200 OK
- [ ] Frontend loads without errors
- [ ] Can send messages to all three agents
- [ ] Agent routing is visible (badges appear)
- [ ] Streaming works (typewriter effect)
- [ ] Session persists after page refresh
- [ ] New Chat button clears conversation
- [ ] Analytics endpoint returns statistics
- [ ] Session API returns conversation history
- [ ] Error handling works (empty message, backend offline)
- [ ] Character limit enforced (2000 chars)
- [ ] CORS allows frontend requests
- [ ] Logs are being written
- [ ] Session files are created

---

## 📊 Expected Performance

- **Initial Query:** 2-4 seconds (routing + retrieval + generation)
- **Cached Query:** 1-2 seconds (routing + cached retrieval + generation)
- **Streaming Latency:** <100ms per token
- **Session Load:** <50ms
- **Analytics Query:** <100ms

---

## 🆘 Common Issues

### Issue: Backend won't start
**Solution:** Check if virtual environment is activated and dependencies installed
```bash
cd packages/backend
source ../../venv/bin/activate
pip install -r requirements.txt
```

### Issue: Frontend won't start
**Solution:** Check if node_modules installed
```bash
cd packages/frontend
npm install
```

### Issue: "ChromaDB not found"
**Solution:** Ensure data ingestion ran
```bash
cd packages/backend
source ../../venv/bin/activate
python3 -m src.ingestion.load_data
```

### Issue: "OpenAI API error"
**Solution:** Check .env file has valid OPENAI_API_KEY
```bash
cat packages/backend/.env
# Should have: OPENAI_API_KEY=sk-...
```

### Issue: CORS errors in browser
**Solution:** Verify backend CORS settings allow localhost:3000
```python
# In src/api/main.py
allow_origins=["http://localhost:3000"]
```

---

## 📝 Notes

- First query to each agent may be slower (cold start)
- ChromaDB creates database files in `data/chroma_db/`
- Session files stored in `data/sessions/`
- Analytics logs in `logs/routing-YYYY-MM-DD.jsonl`
- Frontend state persists in browser localStorage

---

**Happy Testing! 🎉**

