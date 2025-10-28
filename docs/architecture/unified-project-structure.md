# Unified Project Structure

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



