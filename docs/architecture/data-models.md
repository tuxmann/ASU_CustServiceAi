# Data Models


## Session Model

**Purpose:** Represents a user conversation session with persistent state across page refreshes

**Key Attributes:**
- `session_id`: string (UUID v4) - Unique identifier for the session
- `created_at`: string (ISO 8601) - Timestamp of first message
- `updated_at`: string (ISO 8601) - Timestamp of last activity
- `conversation_history`: Message[] - Array of all user and AI messages
- `agent_cache_state`: object - Cached documents for Billing/Policy agents


### TypeScript Interface

```typescript
interface Session {
  session_id: string;
  created_at: string;
  updated_at: string;
  conversation_history: Message[];
  agent_cache_state: {
    billing_cached_docs?: string[];
    policy_cached_docs?: string[];
  };
}

interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  metadata?: {
    agent?: 'billing' | 'technical' | 'policy';
    routing_rationale?: string;
    confidence?: number;
  };
}
```


### Relationships
- Session has many Messages (one-to-many)
- Session stored as single JSON file: `data/sessions/{session_id}.json`
- No database relationships - file-based storage



## Message Model

**Purpose:** Individual user query or AI response within a conversation

**Key Attributes:**
- `role`: 'user' | 'assistant' - Message sender
- `content`: string - Message text (markdown supported for assistant)
- `timestamp`: string (ISO 8601) - When message was created
- `metadata`: object - Additional context (agent type, routing info)


### TypeScript Interface

```typescript
interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  metadata?: MessageMetadata;
}

interface MessageMetadata {
  agent?: 'billing' | 'technical' | 'policy';
  routing_rationale?: string;
  confidence?: number;
  response_time_ms?: number;
}
```


### Relationships
- Message belongs to Session (many-to-one)
- User message followed by assistant message (conversational pairs)



## Document Chunk Model

**Purpose:** Vectorized document chunks stored in ChromaDB for retrieval

**Key Attributes:**
- `id`: string - Unique chunk identifier (auto-generated)
- `text`: string - Chunk content (500-1000 tokens)
- `embedding`: float[] - Vector embedding (1536 dimensions)
- `metadata`: object - Source file, chunk index, domain


### TypeScript Interface

```typescript
interface DocumentChunk {
  id: string;
  text: string;
  embedding: number[]; // 1536-dim vector
  metadata: {
    source_file: string;
    chunk_index: number;
    document_type: string;
    agent_domain: 'billing' | 'technical' | 'policy';
  };
}
```


### Relationships
- Stored in ChromaDB collections: `billing_docs`, `technical_docs`, `policy_docs`
- Multiple chunks per source document
- Retrieved by semantic similarity to query embedding



## Routing Decision Model

**Purpose:** Logged routing decisions for analytics and debugging

**Key Attributes:**
- `timestamp`: string (ISO 8601) - When routing occurred
- `session_id`: string - Associated session
- `user_query`: string - Original user message
- `selected_agent`: 'billing' | 'technical' | 'policy' - Chosen agent
- `confidence`: float - Routing confidence (0-1)
- `routing_rationale`: string - LLM explanation for choice
- `response_time_ms`: int - Total response generation time


### TypeScript Interface

```typescript
interface RoutingDecision {
  timestamp: string;
  session_id: string;
  user_query: string;
  selected_agent: 'billing' | 'technical' | 'policy';
  confidence: number;
  routing_rationale: string;
  response_time_ms: number;
}
```


### Relationships
- One routing decision per user message
- Logged to `logs/routing.jsonl` (JSON Lines format)
- Aggregated for analytics endpoint



