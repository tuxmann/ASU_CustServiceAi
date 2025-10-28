# Tech Stack


## Technology Stack Table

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



