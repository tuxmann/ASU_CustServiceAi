# Testing Strategy


## Testing Pyramid

```
         E2E Tests (10)
       /            \
      Integration Tests (30)
     /                \
    Frontend Unit (50)  Backend Unit (50)
```


## Test Organization


### Frontend Tests

```
packages/frontend/tests/
├── components/
│   ├── ChatInterface.test.tsx        # Component rendering, state management
│   ├── MessageList.test.tsx          # Scroll behavior, message display
│   └── MessageInput.test.tsx         # Input validation, submission
├── hooks/
│   ├── useChat.test.ts               # Chat hook logic
│   └── useStreaming.test.ts          # SSE streaming parsing
└── integration/
    └── api-client.test.ts            # API client error handling
```


### Backend Tests

```
packages/backend/tests/
├── test_api/
│   ├── test_chat_endpoint.py         # Streaming response format
│   ├── test_sessions_endpoint.py     # CRUD operations
│   └── test_error_handling.py        # Global error handler
├── test_agents/
│   ├── test_orchestrator.py          # Routing logic
│   ├── test_billing_agent.py         # Hybrid RAG/CAG behavior
│   ├── test_technical_agent.py       # Pure RAG behavior
│   └── test_policy_agent.py          # Pure CAG behavior
└── test_ingestion/
    ├── test_embedder.py              # Chunking and embedding
    └── test_vector_store.py          # ChromaDB operations
```


### E2E Tests

```
tests/e2e/
├── chat-flow.spec.ts                 # Full conversation flow
├── session-persistence.spec.ts       # Session resume across refreshes
└── error-handling.spec.ts            # Error states and retry
```


## Test Examples


### Frontend Component Test

```typescript
import { render, screen, fireEvent } from '@testing-library/react';
import { MessageInput } from '@/components/chat/MessageInput';

describe('MessageInput', () => {
  it('disables send button when input is empty', () => {
    const onSubmit = jest.fn();
    render(<MessageInput onSubmit={onSubmit} disabled={false} />);
    
    const sendButton = screen.getByRole('button', { name: /send/i });
    expect(sendButton).toBeDisabled();
  });

  it('calls onSubmit when Enter is pressed', () => {
    const onSubmit = jest.fn();
    render(<MessageInput onSubmit={onSubmit} disabled={false} />);
    
    const input = screen.getByPlaceholderText(/ask a question/i);
    fireEvent.change(input, { target: { value: 'Test message' } });
    fireEvent.keyDown(input, { key: 'Enter', code: 'Enter' });
    
    expect(onSubmit).toHaveBeenCalledWith('Test message');
  });
});
```


### Backend API Test

```python
import pytest
from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)

def test_chat_endpoint_returns_sse_stream():
    response = client.post(
        "/api/v1/chat",
        json={"message": "How do I update my payment method?"},
        stream=True
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/event-stream"
    
    events = list(response.iter_lines())
    assert len(events) > 0
    assert b"data:" in events[0]  # SSE format

@pytest.mark.asyncio
async def test_billing_agent_caches_documents():
    from src.agents.billing_agent import BillingAgent
    
    agent = BillingAgent()
    session_cache = {}
    
    # First query should retrieve from ChromaDB
    async for token in agent.process_query("Billing question", session_cache):
        pass
    
    assert "billing_cached_docs" in session_cache
    assert len(session_cache["billing_cached_docs"]) > 0
    
    # Second query should use cache (mock ChromaDB to verify no calls)
    async for token in agent.process_query("Another billing question", session_cache):
        pass
```


### E2E Test

```typescript
import { test, expect } from '@playwright/test';

test('user can submit message and receive streaming response', async ({ page }) => {
  await page.goto('http://localhost:3000');
  
  // Wait for welcome state
  await expect(page.getByText(/how can i help you/i)).toBeVisible();
  
  // Type and submit message
  const input = page.getByPlaceholder(/ask a question/i);
  await input.fill('How do I update my payment method?');
  await page.getByRole('button', { name: /send/i }).click();
  
  // Verify user message appears
  await expect(page.getByText('How do I update my payment method?')).toBeVisible();
  
  // Verify routing notification
  await expect(page.getByText(/routing to billing agent/i)).toBeVisible();
  
  // Verify AI response appears (streaming)
  await expect(page.locator('.ai-message')).toBeVisible({ timeout: 10000 });
  
  // Verify agent badge
  await expect(page.getByText('Billing Agent')).toBeVisible();
  
  // Verify input re-enabled
  await expect(input).toBeEnabled();
});
```



