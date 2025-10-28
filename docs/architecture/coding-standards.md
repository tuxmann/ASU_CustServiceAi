# Coding Standards


## Critical Fullstack Rules

- **Type Sharing:** Always define shared types (Session, Message, API responses) in `packages/shared` and import from there in both frontend and backend
- **API Calls:** Never make direct fetch() calls - always use the `ApiClient` service layer for consistent error handling
- **Environment Variables:** Access only through config objects (`src/utils/config.py`, `src/lib/config.ts`), never `process.env` or `os.getenv` directly in components
- **Error Handling:** All FastAPI routes must use the standard error handler middleware; all frontend API calls must use try-catch
- **Async Consistency:** Backend agents must use async/await patterns; never mix sync/async code
- **Session State:** Never mutate session state directly; always create new objects for immutability
- **Streaming:** Always use Python async generators for backend streaming; frontend must handle SSE reconnection logic
- **Agent Caching:** Billing and Policy agents must check session cache before retrieval; Technical agent must never cache


## Naming Conventions

| Element | Frontend | Backend | Example |
|---------|----------|---------|---------|
| Components | PascalCase | - | `ChatInterface.tsx` |
| Hooks | camelCase with 'use' | - | `useChat.ts` |
| API Routes | - | snake_case files, kebab-case URLs | `/api/v1/chat-stream` |
| Functions | camelCase | snake_case | `handleSubmit()`, `process_query()` |
| Constants | UPPER_SNAKE_CASE | UPPER_SNAKE_CASE | `MAX_MESSAGE_LENGTH` |
| Interfaces/Types | PascalCase | PascalCase (Pydantic) | `Message`, `SessionModel` |



