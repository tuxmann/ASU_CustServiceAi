# Core Workflows


## Workflow 1: First-Time User Chat Submission

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant FastAPI
    participant Orchestrator
    participant Bedrock
    participant Agent
    participant ChromaDB
    participant OpenAI
    participant SessionStore

    User->>Frontend: Types message & clicks Send
    Frontend->>Frontend: Disable input, show loading
    Frontend->>FastAPI: POST /api/v1/chat {message, session_id: null}
    
    FastAPI->>FastAPI: Generate new session_id (UUID)
    FastAPI->>Orchestrator: Invoke graph.astream({message, history: []})
    
    Orchestrator->>Bedrock: Classify query intent
    Bedrock-->>Orchestrator: {"agent": "billing", "confidence": 0.92}
    Orchestrator->>FastAPI: Stream routing event
    FastAPI-->>Frontend: SSE: {type: "routing", agent: "billing"}
    Frontend->>Frontend: Show "Routing to Billing Agent..."
    
    Orchestrator->>Agent: Execute billing_agent.process_query()
    Agent->>ChromaDB: Semantic search billing_docs (k=5)
    ChromaDB-->>Agent: Return top 5 chunks
    Agent->>Agent: Cache retrieved docs in session state
    Agent->>OpenAI: Stream completion with context
    
    loop Token Streaming
        OpenAI-->>Agent: Token chunk
        Agent-->>Orchestrator: Token
        Orchestrator-->>FastAPI: Token
        FastAPI-->>Frontend: SSE: {type: "token", content: "To"}
        Frontend->>Frontend: Append token to message
    end
    
    OpenAI-->>Agent: Stream complete
    Agent-->>Orchestrator: Response complete
    Orchestrator-->>FastAPI: Complete with metadata
    FastAPI->>SessionStore: Save session (message + response + cache)
    FastAPI-->>Frontend: SSE: {type: "complete", session_id, response_time_ms}
    
    Frontend->>Frontend: Save session_id to localStorage
    Frontend->>Frontend: Re-enable input, focus field
    User->>Frontend: Can continue conversation
```



## Workflow 2: Returning User Resume Session

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant LocalStorage
    participant FastAPI
    participant SessionStore

    User->>Frontend: Navigate to chat URL
    Frontend->>LocalStorage: Check for session_id
    LocalStorage-->>Frontend: Return session_id
    
    Frontend->>FastAPI: GET /api/v1/sessions/{session_id}
    FastAPI->>SessionStore: load_session(session_id)
    SessionStore->>SessionStore: Read JSON file
    SessionStore-->>FastAPI: Session object
    
    FastAPI-->>Frontend: {session_id, conversation_history, agent_cache_state}
    Frontend->>Frontend: Render message history
    Frontend->>Frontend: Ready for new message
    
    Note over Frontend,SessionStore: Session state restored including agent caches
```



## Workflow 3: Error Handling with Retry

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant FastAPI
    participant OpenAI

    User->>Frontend: Submit message
    Frontend->>FastAPI: POST /api/v1/chat
    FastAPI->>OpenAI: Stream completion request
    
    OpenAI-->>FastAPI: HTTP 429 (Rate Limit)
    FastAPI->>FastAPI: Catch exception
    FastAPI->>FastAPI: Log error with context
    FastAPI-->>Frontend: SSE: {type: "error", code: "RATE_LIMIT"}
    
    Frontend->>Frontend: Display error message
    Frontend->>Frontend: Show retry button
    Frontend->>Frontend: Re-enable input
    
    User->>Frontend: Click retry
    Frontend->>FastAPI: POST /api/v1/chat (same message)
    FastAPI->>OpenAI: Retry with exponential backoff
    OpenAI-->>FastAPI: Success - stream tokens
    FastAPI-->>Frontend: SSE stream (normal flow)
    Frontend->>Frontend: Display response
```



