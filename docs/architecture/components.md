# Components


## Frontend Components


### ChatInterface Component

**Responsibility:** Main container for the chat experience; orchestrates message display, input handling, and streaming

**Key Interfaces:**
- Props: `initialSessionId?: string`
- State: `messages: Message[]`, `isStreaming: boolean`, `currentSessionId: string | null`
- Calls: `/api/v1/chat` (POST with SSE), `/api/v1/sessions/:id` (GET)

**Dependencies:** MessageList, MessageInput, SessionControls, ApiClient

**Technology Stack:** Next.js App Router page component, React Server Components for initial load, Client Component for interactivity



### MessageList Component

**Responsibility:** Scrollable container displaying conversation history with auto-scroll and overflow indicators

**Key Interfaces:**
- Props: `messages: Message[]`, `isStreaming: boolean`
- Renders: UserMessage and AIMessage components for each message
- Auto-scrolls to bottom on new messages

**Dependencies:** shadcn/ui ScrollArea, UserMessage, AIMessage components

**Technology Stack:** React Client Component (needs interactivity for scroll management)



### AIMessage Component

**Responsibility:** Displays assistant responses with agent badge, markdown content, and timestamp

**Key Interfaces:**
- Props: `message: Message` (includes agent metadata, content, timestamp)
- Renders: AgentBadge, formatted markdown content, relative timestamp

**Dependencies:** AgentBadge, markdown renderer (react-markdown)

**Technology Stack:** React Client Component, shadcn/ui Card



### MessageInput Component

**Responsibility:** Text input with character counter, send button, and submission handling

**Key Interfaces:**
- Props: `onSubmit: (message: string) => void`, `disabled: boolean`
- State: `inputValue: string`, `charCount: number`
- Events: Enter to submit, Shift+Enter for newline

**Dependencies:** shadcn/ui Input, Button

**Technology Stack:** React Client Component with controlled input



### AgentBadge Component

**Responsibility:** Visual indicator showing which specialized agent is responding

**Key Interfaces:**
- Props: `agent: 'billing' | 'technical' | 'policy'`, `variant?: 'full' | 'compact'`
- Renders: Icon + label (full) or icon only (compact)

**Dependencies:** shadcn/ui Badge, Lucide icons

**Technology Stack:** React Client Component (or Server Component if static)



## Backend Components


### LangGraph Orchestrator

**Responsibility:** Routes user queries to appropriate specialized agent based on intent classification

**Key Interfaces:**
- Input: `user_message: str`, `conversation_history: list`, `session_state: dict`
- Output: Streaming generator of routing + response tokens
- State Graph nodes: `analyze_query`, `route_to_agent`, `execute_agent`

**Dependencies:** AWS Bedrock (Nova Lite) for routing LLM, BillingAgent, TechnicalAgent, PolicyAgent

**Technology Stack:** LangGraph StateGraph, Python async generators for streaming



### Billing Agent (Hybrid RAG/CAG)

**Responsibility:** Handles billing queries with first-query RAG retrieval, then session-cached responses

**Key Interfaces:**
- Method: `async def process_query(query: str, session_cache: dict) -> AsyncGenerator[str]`
- Returns: Streaming text tokens
- Caches: Retrieved billing documents in session state after first query

**Dependencies:** ChromaDB `billing_docs` collection, OpenAI GPT-3.5/4, LangChain LCEL chains

**Technology Stack:** Python async, LangChain, ChromaDB Python client



### Technical Agent (Pure RAG)

**Responsibility:** Handles technical support queries with fresh retrieval on every request

**Key Interfaces:**
- Method: `async def process_query(query: str) -> AsyncGenerator[str]`
- Returns: Streaming text tokens
- No caching: Retrieves from ChromaDB on every query

**Dependencies:** ChromaDB `technical_docs` collection, OpenAI GPT-3.5/4

**Technology Stack:** Python async, LangChain RAG chains



### Policy Agent (Pure CAG)

**Responsibility:** Handles policy queries using cached policy documents loaded once at initialization

**Key Interfaces:**
- Method: `async def process_query(query: str) -> AsyncGenerator[str]`
- Initialization: Loads all policy docs from ChromaDB into memory cache
- Returns: Streaming text tokens from cached context

**Dependencies:** ChromaDB `policy_docs` collection (init only), OpenAI GPT-3.5/4

**Technology Stack:** Python async, LangChain with in-memory context



### Session Store

**Responsibility:** Persistent file-based storage for conversation sessions

**Key Interfaces:**
- `save_session(session: Session) -> None` - Writes session to JSON file
- `load_session(session_id: str) -> Session | None` - Reads session from file
- `list_sessions() -> list[SessionSummary]` - Returns all session metadata

**Dependencies:** Python file I/O, JSON serialization, pathlib

**Technology Stack:** Python standard library, file system (`data/sessions/`)



### Analytics Logger

**Responsibility:** Structured logging of routing decisions to JSONL file for analytics

**Key Interfaces:**
- `log_routing(decision: RoutingDecision) -> None` - Appends to routing log
- `get_analytics() -> RoutingAnalytics` - Aggregates log statistics

**Dependencies:** Python logging, structlog for JSON formatting

**Technology Stack:** structlog, JSONL file format (`logs/routing.jsonl`)



## Component Interaction Diagram

```mermaid
graph TD
    User[User] -->|Interacts| ChatInterface[ChatInterface Component]
    ChatInterface -->|Renders| MessageList[MessageList Component]
    ChatInterface -->|Renders| MessageInput[MessageInput Component]
    MessageList -->|Renders| AIMessage[AIMessage Components]
    MessageList -->|Renders| UserMessage[UserMessage Components]
    AIMessage -->|Includes| AgentBadge[AgentBadge Component]
    
    ChatInterface -->|HTTP POST /chat| FastAPI[FastAPI Server]
    ChatInterface -->|HTTP GET /sessions| FastAPI
    
    FastAPI -->|Invokes| Orchestrator[LangGraph Orchestrator]
    Orchestrator -->|Classifies with| BedrockLLM[AWS Bedrock Nova Lite]
    Orchestrator -->|Routes to| BillingAgent[Billing Agent]
    Orchestrator -->|Routes to| TechnicalAgent[Technical Agent]
    Orchestrator -->|Routes to| PolicyAgent[Policy Agent]
    
    BillingAgent -->|First Query| ChromaDB1[(ChromaDB billing_docs)]
    TechnicalAgent -->|Every Query| ChromaDB2[(ChromaDB technical_docs)]
    PolicyAgent -->|Init Only| ChromaDB3[(ChromaDB policy_docs)]
    
    BillingAgent -->|Generate Response| OpenAI[OpenAI GPT-3.5/4]
    TechnicalAgent -->|Generate Response| OpenAI
    PolicyAgent -->|Generate Response| OpenAI
    
    FastAPI -->|Save/Load| SessionStore[Session Store]
    SessionStore -->|Writes JSON| FileSystem[(File System)]
    
    FastAPI -->|Logs Routing| Analytics[Analytics Logger]
    Analytics -->|Writes JSONL| Logs[(logs/routing.jsonl)]
```



