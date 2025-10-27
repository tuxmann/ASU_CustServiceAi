# Advanced Customer Service AI - Fullstack Architecture Document

## Introduction

This document outlines the complete fullstack architecture for the Advanced Customer Service AI system, including backend multi-agent systems, frontend implementation, and their integration. It serves as the single source of truth for AI-driven development, ensuring consistency across the entire technology stack.

This unified approach combines backend and frontend architecture, streamlining the development process for this modern fullstack application where these concerns are deeply integrated.

### Starter Template or Existing Project

**Decision:** N/A - Greenfield project

This is a from-scratch implementation designed to demonstrate advanced LangGraph multi-agent architecture with distinct retrieval strategies (Pure RAG, Pure CAG, Hybrid RAG/CAG). The architecture is intentionally custom-built to showcase portfolio-worthy AI engineering skills rather than relying on pre-built templates.

### Change Log

| Date | Version | Description | Author |
|------|---------|-------------|--------|
| 2025-10-27 | 1.0 | Initial fullstack architecture created | Winston, Architect |

---

## High Level Architecture

### Technical Summary

This system implements a **monorepo fullstack application** with a Python FastAPI backend orchestrating multiple LangGraph agents and a Next.js 14+ frontend providing real-time streaming chat UX. The backend uses **LangGraph for multi-agent orchestration** with OpenAI GPT-4/3.5-turbo and AWS Bedrock (Nova/Claude) for cost-optimized routing and response generation. Vector embeddings are stored in **local ChromaDB** with three distinct collections for three specialized agents (Billing, Technical, Policy), each implementing different retrieval strategies. The frontend uses **Server-Sent Events (SSE)** to stream AI responses token-by-token, with **localStorage-based session persistence** and shadcn/ui components for accessible, responsive UI. This architecture optimizes for **cost efficiency** (cheap routing LLM, cached retrieval) while maintaining **production-quality patterns** (streaming, error handling, session management) suitable for portfolio demonstration.

### Platform and Infrastructure Choice

**Platform:** Local Development + GitHub (with optional cloud deployment path)

**Key Services:**
- **Compute:** Local development (Python uvicorn, Next.js dev server)
- **Vector Database:** ChromaDB (local persistent storage)
- **LLM Providers:** OpenAI API (GPT-3.5/4), AWS Bedrock (Nova Lite/Micro, Claude Haiku)
- **Session Storage:** File system (JSON files in `backend/data/sessions/`)
- **Version Control:** GitHub
- **Optional Deployment:** Vercel (frontend) + AWS Lambda/EC2 (backend) for production

**Deployment Host and Regions:** 
- Development: Local machine
- Production (optional): Vercel Edge Network (global), AWS us-east-1 (backend)

**Rationale:** This is primarily a portfolio/learning project optimized for local development. The architecture avoids cloud vendor lock-in and minimizes costs by using local storage and file-based persistence. If production deployment is needed post-MVP, the modular design allows easy migration to cloud services (S3 for sessions, hosted vector DB, serverless functions).

### Repository Structure

**Structure:** Monorepo with npm workspaces

**Monorepo Tool:** npm workspaces (built-in, zero config)

**Package Organization:**
- `packages/backend/` - Python FastAPI application with LangGraph agents
- `packages/frontend/` - Next.js 14+ TypeScript application
- `packages/shared/` - Shared TypeScript types and constants (minimal for this project)
- Root `package.json` manages workspace scripts for unified dev experience

**Rationale:** npm workspaces provides simplicity without additional tooling overhead (Turborepo, Nx). Since frontend and backend are in different languages, shared code is minimal (just TypeScript interfaces for API contracts).

### High Level Architecture Diagram

```mermaid
graph TB
    User[User Browser] -->|HTTPS| Frontend[Next.js Frontend<br/>Port 3000]
    Frontend -->|POST /api/v1/chat<br/>SSE Stream| Backend[FastAPI Backend<br/>Port 8000]
    Frontend -->|GET /api/v1/sessions| Backend
    
    Backend --> Orchestrator[LangGraph Orchestrator<br/>AWS Bedrock Nova Lite]
    Orchestrator -->|Route Query| BillingAgent[Billing Agent<br/>Hybrid RAG/CAG]
    Orchestrator -->|Route Query| TechnicalAgent[Technical Agent<br/>Pure RAG]
    Orchestrator -->|Route Query| PolicyAgent[Policy Agent<br/>Pure CAG]
    
    BillingAgent -->|First Query| ChromaDB[(ChromaDB<br/>billing_docs)]
    TechnicalAgent -->|Every Query| ChromaDB2[(ChromaDB<br/>technical_docs)]
    PolicyAgent -->|Init Only| ChromaDB3[(ChromaDB<br/>policy_docs)]
    
    BillingAgent -->|Generate| OpenAI[OpenAI GPT-3.5/4]
    TechnicalAgent -->|Generate| OpenAI
    PolicyAgent -->|Generate| OpenAI
    
    Backend -->|Save/Load| SessionStore[(File System<br/>data/sessions/*.json)]
    Backend -->|Log| Analytics[(JSONL Logs<br/>logs/routing.jsonl)]
    
    style Frontend fill:#3B82F6,color:#fff
    style Backend fill:#10B981,color:#fff
    style Orchestrator fill:#8B5CF6,color:#fff
    style BillingAgent fill:#3B82F6,color:#fff
    style TechnicalAgent fill:#10B981,color:#fff
    style PolicyAgent fill:#8B5CF6,color:#fff
```

### Architectural Patterns

- **Monorepo with Language Separation:** Backend (Python) and frontend (TypeScript) coexist in workspace while maintaining clear boundaries - _Rationale:_ Unified development experience without forcing polyglot in single codebase; npm scripts orchestrate both stacks

- **Multi-Agent Orchestration (LangGraph):** State graph routes queries to specialized agents based on intent classification - _Rationale:_ Demonstrates advanced AI architecture; allows distinct retrieval strategies per domain; portfolio-worthy complexity

- **Streaming Response Pattern (SSE):** Backend streams AI tokens to frontend in real-time via Server-Sent Events - _Rationale:_ Improves perceived performance; provides immediate feedback; modern UX expected in chat interfaces

- **Backend for Frontend (BFF) Lite:** FastAPI serves as thin API layer between frontend and LangGraph/LLM services - _Rationale:_ Centralizes session management, error handling, and streaming orchestration; frontend stays simple

- **File-Based Session Persistence:** Sessions stored as JSON files rather than database - _Rationale:_ Simplifies MVP setup; no DB infrastructure needed; sufficient for portfolio demo; easy to migrate later

- **Three-Tier Retrieval Strategy:** Pure RAG (Technical), Pure CAG (Policy), Hybrid (Billing) - _Rationale:_ Demonstrates understanding of RAG vs CAG tradeoffs; optimizes for different use cases; educational showcase

- **Cost-Optimized LLM Selection:** Cheap routing model (Bedrock Nova Lite), more capable response models (GPT-3.5/4) - _Rationale:_ Reduces costs for high-frequency routing decisions; allocates budget to response quality

- **Component-Based UI (shadcn/ui):** Radix UI primitives styled with Tailwind, no heavy component library - _Rationale:_ Accessible by default, customizable, tree-shakeable, modern React patterns

---

## Tech Stack

### Technology Stack Table

| Category | Technology | Version | Purpose | Rationale |
|----------|------------|---------|---------|-----------|
| Frontend Language | TypeScript | 5.3+ | Type-safe frontend development | Catches errors at compile time; excellent IDE support; required for Next.js App Router patterns |
| Frontend Framework | Next.js | 14.2+ | React framework with App Router | Server components, streaming, optimized bundling; industry standard for React apps; Vercel deployment ready |
| UI Component Library | shadcn/ui + Radix UI | Latest | Accessible component primitives | Unstyled, accessible by default, customizable, copy-paste approach avoids dependency bloat |
| State Management | React Context + useState | Built-in | Lightweight state for chat UI | Simple app doesn't need Redux/Zustand; Context sufficient for session state; reduces bundle size |
| CSS Framework | Tailwind CSS | 3.4+ | Utility-first styling | Fast development, consistent design tokens, tree-shakeable, pairs perfectly with shadcn/ui |
| Backend Language | Python | 3.11+ | AI/ML ecosystem compatibility | LangChain/LangGraph native support; rich AI libraries; fast development for AI workflows |
| Backend Framework | FastAPI | 0.110+ | Modern async Python API framework | Native async/await, automatic OpenAPI docs, streaming support via StreamingResponse, type hints |
| API Style | REST with SSE | HTTP/1.1 | Streaming chat API | SSE provides real-time streaming without WebSocket complexity; REST for standard CRUD operations |
| Vector Database | ChromaDB | 0.4.22+ | Persistent vector storage | Local-first, Python-native, no external services, sufficient for 50-100KB document corpus |
| LLM Provider - Routing | AWS Bedrock (Nova Lite) | Latest | Cost-effective query routing | $0.00006/1K tokens (input) - 100x cheaper than GPT-4 for simple classification |
| LLM Provider - Response | OpenAI (GPT-3.5/4) | Latest | High-quality response generation | GPT-3.5-turbo ($0.0005/1K input) balances cost/quality; GPT-4 optional for complex queries |
| Embeddings | OpenAI text-embedding-ada-002 | v2 | Document vectorization | Industry standard, 1536 dimensions, $0.0001/1K tokens, excellent semantic search performance |
| Session Storage | File System (JSON) | N/A | Conversation persistence | Zero setup, debuggable, sufficient for MVP; easy migration to Redis/DB later |
| Frontend Testing | Jest + React Testing Library | Latest | Component and unit tests | React ecosystem standard; accessible testing patterns; fast execution |
| Backend Testing | pytest + pytest-asyncio | Latest | API and agent testing | Python standard, async support, fixture-based mocking, excellent LangChain test utilities |
| E2E Testing | Playwright | 1.42+ | Full user flow testing | Cross-browser, reliable selectors, video/trace debugging, API mocking built-in |
| Build Tool (Frontend) | Next.js built-in | 14.2+ | Frontend bundling | Turbopack for fast dev, optimized production builds, automatic code splitting |
| Build Tool (Backend) | Python venv + pip | Standard | Dependency isolation | Standard Python practice, reproducible builds via requirements.txt |
| Package Manager | npm | 10+ | Monorepo workspace management | Built-in workspaces, lock file for reproducibility, universal JavaScript tool |
| Code Quality (Frontend) | ESLint + Prettier | Latest | TypeScript linting and formatting | Enforces consistent style, catches common errors, integrates with Next.js |
| Code Quality (Backend) | ruff + black | Latest | Python linting and formatting | Fast Rust-based linter, automatic formatting, replaces pylint+flake8+isort |
| CI/CD | GitHub Actions | N/A | Automated testing and deployment | Free for public repos, YAML config, excellent ecosystem integrations |
| Logging (Backend) | Python logging + structlog | Latest | Structured JSON logs | Structured logs for analytics, JSONL format for routing decisions, console debug logs |
| Logging (Frontend) | Console + optional Sentry | Built-in | Client-side error tracking | Console.error for dev, Sentry for production error aggregation (optional) |
| Environment Management | dotenv (backend), Next.js env | Built-in | Configuration management | Separate .env files per package, type-safe access, example files for onboarding |

---

## Data Models

### Session Model

**Purpose:** Represents a user conversation session with persistent state across page refreshes

**Key Attributes:**
- `session_id`: string (UUID v4) - Unique identifier for the session
- `created_at`: string (ISO 8601) - Timestamp of first message
- `updated_at`: string (ISO 8601) - Timestamp of last activity
- `conversation_history`: Message[] - Array of all user and AI messages
- `agent_cache_state`: object - Cached documents for Billing/Policy agents

#### TypeScript Interface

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

#### Relationships
- Session has many Messages (one-to-many)
- Session stored as single JSON file: `data/sessions/{session_id}.json`
- No database relationships - file-based storage

---

### Message Model

**Purpose:** Individual user query or AI response within a conversation

**Key Attributes:**
- `role`: 'user' | 'assistant' - Message sender
- `content`: string - Message text (markdown supported for assistant)
- `timestamp`: string (ISO 8601) - When message was created
- `metadata`: object - Additional context (agent type, routing info)

#### TypeScript Interface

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

#### Relationships
- Message belongs to Session (many-to-one)
- User message followed by assistant message (conversational pairs)

---

### Document Chunk Model

**Purpose:** Vectorized document chunks stored in ChromaDB for retrieval

**Key Attributes:**
- `id`: string - Unique chunk identifier (auto-generated)
- `text`: string - Chunk content (500-1000 tokens)
- `embedding`: float[] - Vector embedding (1536 dimensions)
- `metadata`: object - Source file, chunk index, domain

#### TypeScript Interface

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

#### Relationships
- Stored in ChromaDB collections: `billing_docs`, `technical_docs`, `policy_docs`
- Multiple chunks per source document
- Retrieved by semantic similarity to query embedding

---

### Routing Decision Model

**Purpose:** Logged routing decisions for analytics and debugging

**Key Attributes:**
- `timestamp`: string (ISO 8601) - When routing occurred
- `session_id`: string - Associated session
- `user_query`: string - Original user message
- `selected_agent`: 'billing' | 'technical' | 'policy' - Chosen agent
- `confidence`: float - Routing confidence (0-1)
- `routing_rationale`: string - LLM explanation for choice
- `response_time_ms`: int - Total response generation time

#### TypeScript Interface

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

#### Relationships
- One routing decision per user message
- Logged to `logs/routing.jsonl` (JSON Lines format)
- Aggregated for analytics endpoint

---

## API Specification

### REST API with Server-Sent Events

```yaml
openapi: 3.0.0
info:
  title: Customer Service AI API
  version: 1.0.0
  description: FastAPI backend for multi-agent customer service chat system
servers:
  - url: http://localhost:8000
    description: Local development server
  - url: https://api.example.com
    description: Production server (optional deployment)

paths:
  /health:
    get:
      summary: Health check endpoint
      responses:
        '200':
          description: Service is healthy
          content:
            application/json:
              schema:
                type: object
                properties:
                  status:
                    type: string
                    example: healthy
                  timestamp:
                    type: string
                    format: date-time

  /api/v1/chat:
    post:
      summary: Submit chat message and stream AI response
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required:
                - message
              properties:
                message:
                  type: string
                  maxLength: 2000
                  example: "How do I update my payment method?"
                session_id:
                  type: string
                  format: uuid
                  example: "a3f2b9c1-4d5e-6f7a-8b9c-0d1e2f3a4b5c"
      responses:
        '200':
          description: Server-Sent Events stream
          content:
            text/event-stream:
              schema:
                type: object
                oneOf:
                  - $ref: '#/components/schemas/RoutingEvent'
                  - $ref: '#/components/schemas/TokenEvent'
                  - $ref: '#/components/schemas/CompleteEvent'
        '400':
          description: Invalid request
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/Error'
        '429':
          description: Rate limit exceeded
        '500':
          description: Server error

  /api/v1/sessions/{session_id}:
    get:
      summary: Retrieve session conversation history
      parameters:
        - name: session_id
          in: path
          required: true
          schema:
            type: string
            format: uuid
      responses:
        '200':
          description: Session found
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/Session'
        '404':
          description: Session not found

  /api/v1/sessions:
    get:
      summary: List all sessions
      responses:
        '200':
          description: List of session summaries
          content:
            application/json:
              schema:
                type: array
                items:
                  type: object
                  properties:
                    session_id:
                      type: string
                      format: uuid
                    created_at:
                      type: string
                      format: date-time
                    updated_at:
                      type: string
                      format: date-time
                    message_count:
                      type: integer

  /api/v1/analytics/routing:
    get:
      summary: Routing analytics and statistics
      responses:
        '200':
          description: Aggregated routing stats
          content:
            application/json:
              schema:
                type: object
                properties:
                  total_queries:
                    type: integer
                  queries_by_agent:
                    type: object
                    properties:
                      billing:
                        type: integer
                      technical:
                        type: integer
                      policy:
                        type: integer
                  average_confidence:
                    type: number
                    format: float
                  average_response_time_ms:
                    type: number
                    format: float

components:
  schemas:
    RoutingEvent:
      type: object
      properties:
        type:
          type: string
          enum: [routing]
        content:
          type: string
          example: "Routing to Billing Agent"
        metadata:
          type: object
          properties:
            agent:
              type: string
              enum: [billing, technical, policy]
            rationale:
              type: string
            confidence:
              type: number
              format: float
              minimum: 0
              maximum: 1

    TokenEvent:
      type: object
      properties:
        type:
          type: string
          enum: [token]
        content:
          type: string
          example: "To update"

    CompleteEvent:
      type: object
      properties:
        type:
          type: string
          enum: [complete]
        content:
          type: string
          example: "Response generation complete"
        metadata:
          type: object
          properties:
            session_id:
              type: string
              format: uuid
            response_time_ms:
              type: integer

    Session:
      type: object
      properties:
        session_id:
          type: string
          format: uuid
        created_at:
          type: string
          format: date-time
        updated_at:
          type: string
          format: date-time
        conversation_history:
          type: array
          items:
            $ref: '#/components/schemas/Message'

    Message:
      type: object
      properties:
        role:
          type: string
          enum: [user, assistant]
        content:
          type: string
        timestamp:
          type: string
          format: date-time
        metadata:
          type: object
          properties:
            agent:
              type: string
              enum: [billing, technical, policy]
            routing_rationale:
              type: string
            confidence:
              type: number

    Error:
      type: object
      properties:
        error:
          type: object
          properties:
            code:
              type: string
              example: "INVALID_REQUEST"
            message:
              type: string
              example: "Message cannot be empty"
            timestamp:
              type: string
              format: date-time
```

---

## Components

### Frontend Components

#### ChatInterface Component

**Responsibility:** Main container for the chat experience; orchestrates message display, input handling, and streaming

**Key Interfaces:**
- Props: `initialSessionId?: string`
- State: `messages: Message[]`, `isStreaming: boolean`, `currentSessionId: string | null`
- Calls: `/api/v1/chat` (POST with SSE), `/api/v1/sessions/:id` (GET)

**Dependencies:** MessageList, MessageInput, SessionControls, ApiClient

**Technology Stack:** Next.js App Router page component, React Server Components for initial load, Client Component for interactivity

---

#### MessageList Component

**Responsibility:** Scrollable container displaying conversation history with auto-scroll and overflow indicators

**Key Interfaces:**
- Props: `messages: Message[]`, `isStreaming: boolean`
- Renders: UserMessage and AIMessage components for each message
- Auto-scrolls to bottom on new messages

**Dependencies:** shadcn/ui ScrollArea, UserMessage, AIMessage components

**Technology Stack:** React Client Component (needs interactivity for scroll management)

---

#### AIMessage Component

**Responsibility:** Displays assistant responses with agent badge, markdown content, and timestamp

**Key Interfaces:**
- Props: `message: Message` (includes agent metadata, content, timestamp)
- Renders: AgentBadge, formatted markdown content, relative timestamp

**Dependencies:** AgentBadge, markdown renderer (react-markdown)

**Technology Stack:** React Client Component, shadcn/ui Card

---

#### MessageInput Component

**Responsibility:** Text input with character counter, send button, and submission handling

**Key Interfaces:**
- Props: `onSubmit: (message: string) => void`, `disabled: boolean`
- State: `inputValue: string`, `charCount: number`
- Events: Enter to submit, Shift+Enter for newline

**Dependencies:** shadcn/ui Input, Button

**Technology Stack:** React Client Component with controlled input

---

#### AgentBadge Component

**Responsibility:** Visual indicator showing which specialized agent is responding

**Key Interfaces:**
- Props: `agent: 'billing' | 'technical' | 'policy'`, `variant?: 'full' | 'compact'`
- Renders: Icon + label (full) or icon only (compact)

**Dependencies:** shadcn/ui Badge, Lucide icons

**Technology Stack:** React Client Component (or Server Component if static)

---

### Backend Components

#### LangGraph Orchestrator

**Responsibility:** Routes user queries to appropriate specialized agent based on intent classification

**Key Interfaces:**
- Input: `user_message: str`, `conversation_history: list`, `session_state: dict`
- Output: Streaming generator of routing + response tokens
- State Graph nodes: `analyze_query`, `route_to_agent`, `execute_agent`

**Dependencies:** AWS Bedrock (Nova Lite) for routing LLM, BillingAgent, TechnicalAgent, PolicyAgent

**Technology Stack:** LangGraph StateGraph, Python async generators for streaming

---

#### Billing Agent (Hybrid RAG/CAG)

**Responsibility:** Handles billing queries with first-query RAG retrieval, then session-cached responses

**Key Interfaces:**
- Method: `async def process_query(query: str, session_cache: dict) -> AsyncGenerator[str]`
- Returns: Streaming text tokens
- Caches: Retrieved billing documents in session state after first query

**Dependencies:** ChromaDB `billing_docs` collection, OpenAI GPT-3.5/4, LangChain LCEL chains

**Technology Stack:** Python async, LangChain, ChromaDB Python client

---

#### Technical Agent (Pure RAG)

**Responsibility:** Handles technical support queries with fresh retrieval on every request

**Key Interfaces:**
- Method: `async def process_query(query: str) -> AsyncGenerator[str]`
- Returns: Streaming text tokens
- No caching: Retrieves from ChromaDB on every query

**Dependencies:** ChromaDB `technical_docs` collection, OpenAI GPT-3.5/4

**Technology Stack:** Python async, LangChain RAG chains

---

#### Policy Agent (Pure CAG)

**Responsibility:** Handles policy queries using cached policy documents loaded once at initialization

**Key Interfaces:**
- Method: `async def process_query(query: str) -> AsyncGenerator[str]`
- Initialization: Loads all policy docs from ChromaDB into memory cache
- Returns: Streaming text tokens from cached context

**Dependencies:** ChromaDB `policy_docs` collection (init only), OpenAI GPT-3.5/4

**Technology Stack:** Python async, LangChain with in-memory context

---

#### Session Store

**Responsibility:** Persistent file-based storage for conversation sessions

**Key Interfaces:**
- `save_session(session: Session) -> None` - Writes session to JSON file
- `load_session(session_id: str) -> Session | None` - Reads session from file
- `list_sessions() -> list[SessionSummary]` - Returns all session metadata

**Dependencies:** Python file I/O, JSON serialization, pathlib

**Technology Stack:** Python standard library, file system (`data/sessions/`)

---

#### Analytics Logger

**Responsibility:** Structured logging of routing decisions to JSONL file for analytics

**Key Interfaces:**
- `log_routing(decision: RoutingDecision) -> None` - Appends to routing log
- `get_analytics() -> RoutingAnalytics` - Aggregates log statistics

**Dependencies:** Python logging, structlog for JSON formatting

**Technology Stack:** structlog, JSONL file format (`logs/routing.jsonl`)

---

### Component Interaction Diagram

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

---

## External APIs

### OpenAI API

- **Purpose:** Text embeddings generation and LLM response generation
- **Documentation:** https://platform.openai.com/docs/api-reference
- **Base URL(s):** `https://api.openai.com/v1`
- **Authentication:** Bearer token via `OPENAI_API_KEY` header
- **Rate Limits:** Tier-based (varies by account); typically 500 RPM for free tier, 5000+ for paid

**Key Endpoints Used:**
- `POST /embeddings` - Generate vector embeddings for document chunks during ingestion
- `POST /chat/completions` - Generate agent responses with streaming support

**Integration Notes:** 
- Use `stream=True` parameter for token-by-token streaming
- Implement retry logic with exponential backoff for rate limits (429 errors)
- Monitor token usage for cost optimization
- Consider caching embeddings to avoid regeneration

---

### AWS Bedrock API

- **Purpose:** Cost-effective LLM for query routing classification
- **Documentation:** https://docs.aws.amazon.com/bedrock/latest/userguide/
- **Base URL(s):** `https://bedrock-runtime.{region}.amazonaws.com`
- **Authentication:** AWS Signature V4 (boto3 handles automatically)
- **Rate Limits:** Model-dependent; Nova Lite typically 200+ RPM

**Key Endpoints Used:**
- `POST /model/{modelId}/invoke` - Invoke Nova Lite/Micro or Claude Haiku for routing decisions
- Model IDs: `amazon.nova-lite-v1:0`, `amazon.nova-micro-v1:0`, `anthropic.claude-3-haiku-20240307-v1:0`

**Integration Notes:**
- Use boto3 client for Python integration
- Configure AWS credentials via environment variables or IAM roles
- Routing prompts should be concise (minimize token usage)
- Fallback to OpenAI if Bedrock unavailable (graceful degradation)

---

## Core Workflows

### Workflow 1: First-Time User Chat Submission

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

---

### Workflow 2: Returning User Resume Session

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

---

### Workflow 3: Error Handling with Retry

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

---

## Unified Project Structure

```
CustServiceAi/
├── .github/                           # CI/CD and GitHub config
│   └── workflows/
│       ├── backend-tests.yml          # Python test suite
│       ├── frontend-tests.yml         # Next.js test suite
│       └── e2e-tests.yml              # Playwright E2E tests
│
├── packages/                          # Monorepo packages
│   ├── backend/                       # Python FastAPI application
│   │   ├── src/
│   │   │   ├── api/                   # FastAPI routes and app
│   │   │   │   ├── main.py            # FastAPI app initialization
│   │   │   │   ├── routes/
│   │   │   │   │   ├── chat.py        # POST /chat endpoint
│   │   │   │   │   ├── sessions.py    # Session CRUD endpoints
│   │   │   │   │   └── analytics.py   # Routing analytics endpoint
│   │   │   │   └── middleware/
│   │   │   │       ├── cors.py        # CORS configuration
│   │   │   │       ├── error_handler.py  # Global error handling
│   │   │   │       └── rate_limiter.py   # Rate limiting logic
│   │   │   ├── agents/                # LangGraph agents
│   │   │   │   ├── orchestrator.py    # Main orchestrator graph
│   │   │   │   ├── billing_agent.py   # Hybrid RAG/CAG
│   │   │   │   ├── technical_agent.py # Pure RAG
│   │   │   │   └── policy_agent.py    # Pure CAG
│   │   │   ├── ingestion/             # Data pipeline
│   │   │   │   ├── embedder.py        # Embedding generation
│   │   │   │   └── vector_store.py    # ChromaDB operations
│   │   │   ├── storage/               # Session persistence
│   │   │   │   └── session_store.py   # File-based session management
│   │   │   ├── logging/               # Analytics logging
│   │   │   │   └── analytics.py       # Routing decision logger
│   │   │   ├── models/                # Pydantic models
│   │   │   │   ├── session.py         # Session schema
│   │   │   │   ├── message.py         # Message schema
│   │   │   │   └── routing.py         # Routing decision schema
│   │   │   └── utils/                 # Utilities
│   │   │       ├── config.py          # Environment config
│   │   │       └── llm_clients.py     # OpenAI/Bedrock clients
│   │   ├── data/                      # Data storage
│   │   │   ├── raw/                   # Source documents
│   │   │   │   ├── billing/           # Billing domain docs
│   │   │   │   ├── technical/         # Technical docs
│   │   │   │   └── policy/            # Policy docs
│   │   │   ├── chroma_db/             # ChromaDB persistent storage
│   │   │   └── sessions/              # Session JSON files
│   │   ├── logs/                      # Application logs
│   │   │   └── routing.jsonl          # Routing analytics log
│   │   ├── scripts/                   # Utility scripts
│   │   │   ├── ingest_data.py         # Run full ingestion pipeline
│   │   │   └── create_mock_docs.py    # Generate mock documents
│   │   ├── tests/                     # Backend tests
│   │   │   ├── test_api/
│   │   │   ├── test_agents/
│   │   │   ├── test_ingestion/
│   │   │   └── conftest.py            # Pytest fixtures
│   │   ├── requirements.txt           # Python dependencies
│   │   ├── .env.example               # Environment template
│   │   └── README.md                  # Backend setup guide
│   │
│   ├── frontend/                      # Next.js application
│   │   ├── src/
│   │   │   ├── app/                   # App Router
│   │   │   │   ├── page.tsx           # Main chat interface
│   │   │   │   ├── layout.tsx         # Root layout
│   │   │   │   └── globals.css        # Global styles
│   │   │   ├── components/            # React components
│   │   │   │   ├── chat/
│   │   │   │   │   ├── ChatInterface.tsx
│   │   │   │   │   ├── MessageList.tsx
│   │   │   │   │   ├── MessageInput.tsx
│   │   │   │   │   ├── UserMessage.tsx
│   │   │   │   │   └── AIMessage.tsx
│   │   │   │   ├── ui/                # shadcn/ui components
│   │   │   │   │   ├── button.tsx
│   │   │   │   │   ├── input.tsx
│   │   │   │   │   ├── card.tsx
│   │   │   │   │   ├── badge.tsx
│   │   │   │   │   └── scroll-area.tsx
│   │   │   │   ├── AgentBadge.tsx
│   │   │   │   ├── SessionControls.tsx
│   │   │   │   └── ErrorMessage.tsx
│   │   │   ├── lib/                   # Utilities
│   │   │   │   ├── api.ts             # API client functions
│   │   │   │   ├── utils.ts           # Helper functions
│   │   │   │   └── types.ts           # TypeScript interfaces
│   │   │   ├── hooks/                 # Custom hooks
│   │   │   │   ├── useChat.ts         # Chat state management
│   │   │   │   ├── useSession.ts      # Session persistence
│   │   │   │   └── useStreaming.ts    # SSE streaming hook
│   │   │   └── styles/                # Additional styles
│   │   ├── public/                    # Static assets
│   │   │   └── favicon.ico
│   │   ├── tests/                     # Frontend tests
│   │   │   ├── components/
│   │   │   └── integration/
│   │   ├── package.json
│   │   ├── tsconfig.json
│   │   ├── tailwind.config.ts
│   │   ├── postcss.config.js
│   │   ├── next.config.js
│   │   ├── .env.local.example
│   │   └── README.md
│   │
│   └── shared/                        # Shared TypeScript types
│       ├── src/
│       │   ├── types/
│       │   │   ├── session.ts         # Shared Session interface
│       │   │   ├── message.ts         # Shared Message interface
│       │   │   └── api.ts             # API request/response types
│       │   └── constants/
│       │       └── agents.ts          # Agent type constants
│       ├── package.json
│       └── tsconfig.json
│
├── docs/                              # Project documentation
│   ├── prd.md                         # Product requirements
│   ├── front-end-spec.md              # Frontend UI/UX spec
│   └── architecture.md                # This file
│
├── scripts/                           # Root-level scripts
│   └── setup.sh                       # Initial project setup
│
├── .gitignore                         # Git ignore patterns
├── .editorconfig                      # Editor configuration
├── package.json                       # Root package.json (workspaces)
├── package-lock.json                  # Lock file
└── README.md                          # Project README
```

---

## Development Workflow

### Local Development Setup

#### Prerequisites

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

#### Initial Setup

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

#### Development Commands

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

### Environment Configuration

#### Required Environment Variables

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

---

## Deployment Architecture

### Deployment Strategy

**Frontend Deployment:**
- **Platform:** Vercel (recommended) or Netlify
- **Build Command:** `npm run build` (Next.js production build)
- **Output Directory:** `.next` (handled automatically by Vercel)
- **CDN/Edge:** Vercel Edge Network (global, automatic)
- **Environment Variables:** Set in Vercel dashboard (NEXT_PUBLIC_API_URL)

**Backend Deployment:**
- **Platform:** AWS Lambda + API Gateway (serverless) OR AWS EC2 (traditional server)
- **Build Command:** `pip install -r requirements.txt` (dependencies only, no build step)
- **Deployment Method:** 
  - Lambda: Package as zip with dependencies, deploy via AWS CLI or SAM
  - EC2: Docker container or direct Python deployment with systemd
- **ChromaDB:** Mount EFS (Elastic File System) for persistent storage OR migrate to hosted vector DB (Pinecone, Weaviate)
- **Sessions:** Migrate to S3 for serverless OR Redis for managed state

### CI/CD Pipeline

```yaml
# .github/workflows/ci.yml
name: CI/CD Pipeline

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  backend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - name: Install dependencies
        working-directory: ./packages/backend
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt
          pip install pytest pytest-asyncio pytest-cov
      - name: Run tests
        working-directory: ./packages/backend
        run: pytest tests/ --cov --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v3

  frontend-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: '20'
      - name: Install dependencies
        run: npm ci
      - name: Run tests
        working-directory: ./packages/frontend
        run: npm run test --coverage
      - name: Lint
        run: npm run lint

  e2e-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
      - uses: actions/setup-python@v5
      - name: Install dependencies
        run: |
          npm ci
          cd packages/backend && pip install -r requirements.txt
      - name: Start services
        run: npm run dev &
      - name: Run E2E tests
        run: npx playwright test
```

### Environments

| Environment | Frontend URL | Backend URL | Purpose |
|-------------|-------------|-------------|---------|
| Development | http://localhost:3000 | http://localhost:8000 | Local development and testing |
| Staging | https://staging.example.com | https://api-staging.example.com | Pre-production testing and demos |
| Production | https://app.example.com | https://api.example.com | Live environment (optional for portfolio) |

---

## Security and Performance

### Security Requirements

**Frontend Security:**
- **CSP Headers:** `Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline'; connect-src 'self' http://localhost:8000`
- **XSS Prevention:** React's built-in escaping, sanitize markdown with `react-markdown`
- **Secure Storage:** localStorage for session IDs only (no sensitive data); HTTPS in production

**Backend Security:**
- **Input Validation:** Pydantic models validate all request bodies; max message length 2000 chars
- **Rate Limiting:** 10 requests/minute per session_id using in-memory store (upgrade to Redis for production)
- **CORS Policy:** Restrict to `http://localhost:3000` (dev) and production frontend domain

**Authentication Security:**
- **Token Storage:** Not applicable (no user auth in MVP)
- **Session Management:** Session IDs are UUIDs (hard to guess); stored in files with read permissions
- **API Keys:** Stored in environment variables, never committed to Git

### Performance Optimization

**Frontend Performance:**
- **Bundle Size Target:** < 200KB gzipped for initial JS bundle
- **Loading Strategy:** Code splitting with dynamic imports; lazy load non-critical components
- **Caching Strategy:** Next.js automatic static optimization; CDN caching for assets

**Backend Performance:**
- **Response Time Target:** < 500ms for routing decision, < 2s for full response (depends on LLM)
- **Database Optimization:** ChromaDB indexes optimized for cosine similarity search; top-k limited to 5 results
- **Caching Strategy:** Agent-level caching (Policy: all docs, Billing: session-based); no Redis needed for MVP

---

## Testing Strategy

### Testing Pyramid

```
         E2E Tests (10)
       /            \
      Integration Tests (30)
     /                \
    Frontend Unit (50)  Backend Unit (50)
```

### Test Organization

#### Frontend Tests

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

#### Backend Tests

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

#### E2E Tests

```
tests/e2e/
├── chat-flow.spec.ts                 # Full conversation flow
├── session-persistence.spec.ts       # Session resume across refreshes
└── error-handling.spec.ts            # Error states and retry
```

### Test Examples

#### Frontend Component Test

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

#### Backend API Test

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

#### E2E Test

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

---

## Coding Standards

### Critical Fullstack Rules

- **Type Sharing:** Always define shared types (Session, Message, API responses) in `packages/shared` and import from there in both frontend and backend
- **API Calls:** Never make direct fetch() calls - always use the `ApiClient` service layer for consistent error handling
- **Environment Variables:** Access only through config objects (`src/utils/config.py`, `src/lib/config.ts`), never `process.env` or `os.getenv` directly in components
- **Error Handling:** All FastAPI routes must use the standard error handler middleware; all frontend API calls must use try-catch
- **Async Consistency:** Backend agents must use async/await patterns; never mix sync/async code
- **Session State:** Never mutate session state directly; always create new objects for immutability
- **Streaming:** Always use Python async generators for backend streaming; frontend must handle SSE reconnection logic
- **Agent Caching:** Billing and Policy agents must check session cache before retrieval; Technical agent must never cache

### Naming Conventions

| Element | Frontend | Backend | Example |
|---------|----------|---------|---------|
| Components | PascalCase | - | `ChatInterface.tsx` |
| Hooks | camelCase with 'use' | - | `useChat.ts` |
| API Routes | - | snake_case files, kebab-case URLs | `/api/v1/chat-stream` |
| Functions | camelCase | snake_case | `handleSubmit()`, `process_query()` |
| Constants | UPPER_SNAKE_CASE | UPPER_SNAKE_CASE | `MAX_MESSAGE_LENGTH` |
| Interfaces/Types | PascalCase | PascalCase (Pydantic) | `Message`, `SessionModel` |

---

## Error Handling Strategy

### Error Flow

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

### Error Response Format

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

### Frontend Error Handling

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

### Backend Error Handling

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

---

## Monitoring and Observability

### Monitoring Stack

- **Frontend Monitoring:** Browser console logging (development), Sentry (optional production) for error tracking
- **Backend Monitoring:** Python logging module with structlog for JSON formatting; stdout/stderr captured by deployment platform
- **Error Tracking:** Sentry integration (optional) for both frontend and backend with source maps
- **Performance Monitoring:** Lighthouse CI for frontend metrics; backend response times logged in analytics

### Key Metrics

**Frontend Metrics:**
- Core Web Vitals (LCP, FID, CLS) - Target: LCP < 2.5s, FID < 100ms
- JavaScript errors (count, stack traces)
- API response times (from frontend perspective)
- User interactions (message submissions, retries)

**Backend Metrics:**
- Request rate (requests per minute)
- Error rate (percentage of 4xx/5xx responses)
- Response time (p50, p95, p99) - Target: p95 < 2s for full response
- LLM provider latency (separate for routing vs generation)
- ChromaDB query performance (similarity search time)
- Agent routing distribution (billing vs technical vs policy)

---

## Next Steps for Development

1. **Initialize Repository Structure** - Create monorepo directories and package.json files
2. **Setup Backend Foundation** - FastAPI app, basic health endpoint, environment config
3. **Create Mock Documents** - Generate realistic customer service content for three domains
4. **Build Data Pipeline** - Embedder and ChromaDB ingestion scripts
5. **Implement LangGraph Agents** - Orchestrator and three specialized agents
6. **Build FastAPI Endpoints** - Chat streaming, sessions, analytics
7. **Setup Next.js Frontend** - App Router structure, shadcn/ui components
8. **Implement Chat UI** - Message list, input, streaming display
9. **Integrate Frontend-Backend** - API client, SSE handling, session management
10. **Add Testing** - Unit tests for critical paths, E2E tests for user flows
11. **Documentation and Demo** - README, demo video, portfolio writeup

---

**End of Architecture Document**

*This document serves as the definitive technical reference for implementing the Advanced Customer Service AI system. All development decisions should align with the patterns, technologies, and structures defined herein.*
