# Monitoring and Observability


## Monitoring Stack

- **Frontend Monitoring:** Browser console logging (development), Sentry (optional production) for error tracking
- **Backend Monitoring:** Python logging module with structlog for JSON formatting; stdout/stderr captured by deployment platform
- **Error Tracking:** Sentry integration (optional) for both frontend and backend with source maps
- **Performance Monitoring:** Lighthouse CI for frontend metrics; backend response times logged in analytics


## Key Metrics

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



