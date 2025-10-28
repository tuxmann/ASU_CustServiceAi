# Security and Performance


## Security Requirements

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


## Performance Optimization

**Frontend Performance:**
- **Bundle Size Target:** < 200KB gzipped for initial JS bundle
- **Loading Strategy:** Code splitting with dynamic imports; lazy load non-critical components
- **Caching Strategy:** Next.js automatic static optimization; CDN caching for assets

**Backend Performance:**
- **Response Time Target:** < 500ms for routing decision, < 2s for full response (depends on LLM)
- **Database Optimization:** ChromaDB indexes optimized for cosine similarity search; top-k limited to 5 results
- **Caching Strategy:** Agent-level caching (Policy: all docs, Billing: session-based); no Redis needed for MVP



