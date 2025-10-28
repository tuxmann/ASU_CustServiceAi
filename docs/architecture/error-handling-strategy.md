# Error Handling Strategy


## Error Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant FastAPI
    participant Agent
    participant LLM

    User->>Frontend: Submit message
    Frontend->>FastAPI: POST /api/v1/chat
    FastAPI->>Agent: Process query
    Agent->>LLM: API call
    LLM-->>Agent: Error (Rate Limit 429)
    
    Agent->>Agent: Catch LLMException
    Agent-->>FastAPI: Raise HTTPException(429)
    FastAPI->>FastAPI: Global error handler
    FastAPI->>FastAPI: Log error with context
    FastAPI-->>Frontend: JSON error response
    
    Frontend->>Frontend: Parse error
    Frontend->>Frontend: Display user-friendly message
    Frontend->>Frontend: Show retry button
    Frontend->>Frontend: Re-enable input
    
    User->>Frontend: Click retry
    Frontend->>FastAPI: Retry with same payload
```


## Error Response Format

```typescript
interface ApiError {
  error: {
    code: string;           // "RATE_LIMIT", "LLM_UNAVAILABLE", "INVALID_REQUEST"
    message: string;        // User-friendly message
    details?: Record<string, any>;  // Additional context for debugging
    timestamp: string;      // ISO 8601 timestamp
    requestId: string;      // Unique ID for tracing
  };
}
```


## Frontend Error Handling

```typescript
// src/lib/api.ts
export async function sendChatMessage(message: string, sessionId?: string): Promise<EventSource> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, session_id: sessionId }),
    });

    if (!response.ok) {
      const error: ApiError = await response.json();
      throw new ApiException(error.error.code, error.error.message);
    }

    return new EventSource(response.url);
  } catch (error) {
    if (error instanceof ApiException) {
      throw error;
    }
    throw new ApiException('NETWORK_ERROR', 'Unable to connect to server');
  }
}

// Usage in component
try {
  const eventSource = await sendChatMessage(message, sessionId);
  // Handle stream...
} catch (error) {
  if (error.code === 'RATE_LIMIT') {
    setError('Too many requests. Please wait a moment.');
  } else {
    setError('Something went wrong. Please try again.');
  }
}
```


## Backend Error Handling

```python
# src/api/middleware/error_handler.py
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
import logging
import uuid

logger = logging.getLogger(__name__)

async def global_exception_handler(request: Request, exc: Exception):
    request_id = str(uuid.uuid4())
    
    if isinstance(exc, HTTPException):
        status_code = exc.status_code
        code = f"HTTP_{status_code}"
        message = exc.detail
    elif isinstance(exc, LLMProviderException):
        status_code = 503
        code = "LLM_UNAVAILABLE"
        message = "AI service temporarily unavailable. Please try again."
    else:
        status_code = 500
        code = "INTERNAL_ERROR"
        message = "An unexpected error occurred."
    
    logger.error(f"Request {request_id} failed: {exc}", exc_info=True)
    
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "timestamp": datetime.utcnow().isoformat(),
                "requestId": request_id
            }
        }
    )

# Usage in route
@router.post("/chat")
async def chat(request: ChatRequest):
    if not request.message or len(request.message) > 2000:
        raise HTTPException(400, "Message must be 1-2000 characters")
    
    try:
        async for event in orchestrator.stream_response(request.message):
            yield event
    except RateLimitException:
        raise HTTPException(429, "Rate limit exceeded")
    except Exception as e:
        # Global handler catches this
        raise
```



