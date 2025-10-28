# Section 7: Next Steps


## UX Expert Prompt

Sally, the PRD for the Advanced Customer Service AI project is complete and saved as `docs/prd.md`.

**Key Context for UI/UX Specification:**

- This is a B2C customer service chat portal with three specialized AI agents
- Focus on desktop web experience (Next.js + shadcn/ui)
- Real-time streaming responses with agent transparency
- Session persistence and conversation history
- Anonymous users, no authentication required for MVP

Please review the PRD, especially:

- Section 3: User Interface Design Goals
- Functional Requirements FR1, FR6, FR7, FR11, FR12
- Epic 5: Frontend Chat Interface stories

Create a comprehensive UI/UX specification using `front-end-spec-tmpl.yaml` that provides detailed design guidance for implementing the chat interface.


## Architect Prompt

Winston, after the UX Expert completes the frontend specification, you'll create the technical architecture.

**Key Context for Architecture:**

- Monorepo with npm workspaces (Python backend + Next.js frontend)
- Multi-agent LangGraph system with OpenAI + AWS Bedrock
- ChromaDB for vector storage (local persistent)
- Three distinct retrieval strategies: Pure RAG, Pure CAG, Hybrid
- Session persistence with file-based storage
- Streaming API responses

Please use `fullstack-architecture-tmpl.yaml` to create a comprehensive architecture document covering both backend agent system and frontend implementation.

