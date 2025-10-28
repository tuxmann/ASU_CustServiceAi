# High Level Architecture


## Technical Summary

This system implements a **monorepo fullstack application** with a Python FastAPI backend orchestrating multiple LangGraph agents and a Next.js 14+ frontend providing real-time streaming chat UX. The backend uses **LangGraph for multi-agent orchestration** with OpenAI GPT-4/3.5-turbo and AWS Bedrock (Nova/Claude) for cost-optimized routing and response generation. Vector embeddings are stored in **local ChromaDB** with three distinct collections for three specialized agents (Billing, Technical, Policy), each implementing different retrieval strategies. The frontend uses **Server-Sent Events (SSE)** to stream AI responses token-by-token, with **localStorage-based session persistence** and shadcn/ui components for accessible, responsive UI. This architecture optimizes for **cost efficiency** (cheap routing LLM, cached retrieval) while maintaining **production-quality patterns** (streaming, error handling, session management) suitable for portfolio demonstration.


## Platform and Infrastructure Choice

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


## Repository Structure

**Structure:** Monorepo with npm workspaces

**Monorepo Tool:** npm workspaces (built-in, zero config)

**Package Organization:**
- `packages/backend/` - Python FastAPI application with LangGraph agents
- `packages/frontend/` - Next.js 14+ TypeScript application
- `packages/shared/` - Shared TypeScript types and constants (minimal for this project)
- Root `package.json` manages workspace scripts for unified dev experience

**Rationale:** npm workspaces provides simplicity without additional tooling overhead (Turborepo, Nx). Since frontend and backend are in different languages, shared code is minimal (just TypeScript interfaces for API contracts).


## High Level Architecture Diagram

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


## Architectural Patterns

- **Monorepo with Language Separation:** Backend (Python) and frontend (TypeScript) coexist in workspace while maintaining clear boundaries - _Rationale:_ Unified development experience without forcing polyglot in single codebase; npm scripts orchestrate both stacks

- **Multi-Agent Orchestration (LangGraph):** State graph routes queries to specialized agents based on intent classification - _Rationale:_ Demonstrates advanced AI architecture; allows distinct retrieval strategies per domain; portfolio-worthy complexity

- **Streaming Response Pattern (SSE):** Backend streams AI tokens to frontend in real-time via Server-Sent Events - _Rationale:_ Improves perceived performance; provides immediate feedback; modern UX expected in chat interfaces

- **Backend for Frontend (BFF) Lite:** FastAPI serves as thin API layer between frontend and LangGraph/LLM services - _Rationale:_ Centralizes session management, error handling, and streaming orchestration; frontend stays simple

- **File-Based Session Persistence:** Sessions stored as JSON files rather than database - _Rationale:_ Simplifies MVP setup; no DB infrastructure needed; sufficient for portfolio demo; easy to migrate later

- **Three-Tier Retrieval Strategy:** Pure RAG (Technical), Pure CAG (Policy), Hybrid (Billing) - _Rationale:_ Demonstrates understanding of RAG vs CAG tradeoffs; optimizes for different use cases; educational showcase

- **Cost-Optimized LLM Selection:** Cheap routing model (Bedrock Nova Lite), more capable response models (GPT-3.5/4) - _Rationale:_ Reduces costs for high-frequency routing decisions; allocates budget to response quality

- **Component-Based UI (shadcn/ui):** Radix UI primitives styled with Tailwind, no heavy component library - _Rationale:_ Accessible by default, customizable, tree-shakeable, modern React patterns



