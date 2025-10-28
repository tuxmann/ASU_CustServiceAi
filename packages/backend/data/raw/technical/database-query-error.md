# Database Query Error - Bug Report Template

## Bug Report: Intermittent 500 Errors on Session Retrieval

**Reported By:** Technical Support Team
**Date:** October 25, 2025
**Severity:** High
**Status:** Investigating
**Affected Versions:** API v1.2.3+

## Summary

Users intermittently receive HTTP 500 errors when attempting to retrieve session history via GET /api/v1/sessions/{id}. Error rate approximately 2-3% of requests.

## Symptoms

**User-Facing Symptoms:**
- "Unable to load conversation history" message
- Previous messages not displaying in chat interface
- Error message: "Something went wrong. Please try again."

**Server Logs:**
```
[ERROR] 2025-10-25 14:32:17 - Database query timeout
QueryException: Operation timed out after 5000ms
Query: SELECT * FROM sessions WHERE session_id = ? AND user_id = ?
```

## Reproduction Steps

1. Create new session via POST /api/v1/sessions
2. Send 20-30 messages to build conversation history
3. Attempt to retrieve session via GET /api/v1/sessions/{session_id}
4. Error occurs approximately 1 in 50 requests

**Inconsistent Reproduction:**
- More likely during peak usage hours (12pm-2pm EST)
- Correlates with high concurrent user count (>500 active)
- Affects both old and new sessions
- No pattern by specific users or accounts

## Expected Behavior

Session retrieval should return complete conversation history within 200-500ms with 99.9% success rate.

**Expected Response:**
```json
{
  "session_id": "sess_abc123",
  "created_at": "2025-10-25T10:00:00Z",
  "messages": [
    {"id": "msg_1", "content": "...", "role": "user"},
    {"id": "msg_2", "content": "...", "role": "assistant"}
  ]
}
```

## Actual Behavior

Request times out after 5 seconds, returns HTTP 500.

**Actual Response:**
```json
{
  "error": {
    "code": "internal_error",
    "message": "An internal server error occurred",
    "type": "server_error",
    "request_id": "req_xyz789"
  }
}
```

## Technical Details

### Environment
- **API Version:** v1.2.3
- **Database:** PostgreSQL 14.5
- **Connection Pool:** 50 connections
- **Region:** US-East-1

### Error Logs

```
[2025-10-25 14:32:17.543] ERROR - Database query timeout
Stack trace:
  at QueryExecutor.execute (database.py:245)
  at SessionRepository.get_session (repositories/session.py:67)
  at SessionService.retrieve (services/session.py:89)
  at GET /api/v1/sessions/{id} (routes/sessions.py:34)
  
Connection pool status:
  Active: 48/50
  Waiting: 12
  Idle: 2
```

### Metrics at Time of Error

**Database Metrics:**
- Query latency (p95): 2.3s (normal: 50ms)
- Active connections: 48/50 (96% utilization)
- Slow queries (>1s): 7 concurrent
- Lock waits: 3

**Application Metrics:**
- Request rate: 145 req/sec
- Error rate: 2.8%
- CPU: 65%
- Memory: 71%

## Impact Assessment

### User Impact
- **Affected Users:** ~3% of active users
- **Frequency:** 2-3% of session retrieval requests
- **Severity:** High - prevents conversation history viewing
- **Workaround:** Refresh page or start new session

### Business Impact
- Negative user experience
- Potential churn risk
- Support ticket volume increase (+15%)
- No revenue impact directly

### Technical Impact
- Database connection pool saturation
- Cascading timeouts during peak hours
- Monitoring alerts firing

## Root Cause Analysis

### Hypothesis 1: Missing Database Index

**Evidence:**
- Query execution plan shows full table scan
- Query time increases with session table size
- No index on (session_id, user_id) composite key

**Investigation:**
```sql
EXPLAIN ANALYZE
SELECT * FROM sessions WHERE session_id = 'sess_abc' AND user_id = 'user_123';

-- Result: Seq Scan on sessions (cost=0.00..12543.67 rows=1)
-- Missing index on (session_id, user_id)
```

**Likelihood:** High

### Hypothesis 2: Connection Pool Exhaustion

**Evidence:**
- Pool utilization peaks at 96% during errors
- 12 requests waiting for available connection
- Correlates with peak traffic periods

**Investigation:**
```python
# Current pool configuration
DATABASE_POOL_SIZE = 50
DATABASE_POOL_TIMEOUT = 5  # seconds
```

**Likelihood:** Medium

### Hypothesis 3: Lock Contention

**Evidence:**
- Occasional lock waits in logs
- Concurrent writes to sessions table (updates for last_activity)
- Row-level locks held during long queries

**Investigation:**
```sql
SELECT * FROM pg_locks WHERE relation = 'sessions'::regclass;
-- Shows occasional exclusive locks on session rows
```

**Likelihood:** Low to Medium

## Proposed Solutions

### Solution 1: Add Database Index (Primary Fix)

**Implementation:**
```sql
CREATE INDEX CONCURRENTLY idx_sessions_lookup 
ON sessions(session_id, user_id) 
INCLUDE (created_at, updated_at);
```

**Expected Impact:**
- Query time: 2.3s → <50ms (95%+ improvement)
- Index size: ~50 MB
- Build time: ~10 minutes (concurrent, no downtime)

**Risk:** Low
**Effort:** 1 hour
**Priority:** P0 - Deploy immediately

### Solution 2: Increase Connection Pool Size

**Implementation:**
```python
DATABASE_POOL_SIZE = 100  # from 50
DATABASE_POOL_TIMEOUT = 10  # from 5
```

**Expected Impact:**
- Reduce connection wait times
- Handle 2x concurrent requests
- Requires database instance upgrade (50 → 100 max connections)

**Risk:** Medium (requires database configuration change)
**Effort:** 2 hours
**Priority:** P1 - Deploy after Solution 1

### Solution 3: Query Optimization

**Implementation:**
```python
# Before: Load all messages
session = db.query(Session).filter_by(id=session_id).first()
messages = session.messages.all()  # Lazy load

# After: Eager load with pagination
session = (
    db.query(Session)
    .filter_by(id=session_id)
    .options(
        selectinload(Session.messages)
        .limit(50)  # Limit messages
        .order_by(Message.created_at.desc())
    )
    .first()
)
```

**Expected Impact:**
- Reduce data transfer
- Faster query execution
- Better memory usage

**Risk:** Low
**Effort:** 4 hours (includes testing)
**Priority:** P1

## Deployment Plan

### Phase 1: Immediate Fix (1 hour)
1. Add database index (Solution 1)
2. Deploy during low-traffic window (3am EST)
3. Monitor for 24 hours

### Phase 2: Performance Improvements (1 week)
1. Implement query optimization (Solution 3)
2. Deploy to staging for testing
3. Gradual rollout to production (10% → 50% → 100%)

### Phase 3: Scalability (2 weeks)
1. Increase connection pool (Solution 2)
2. Coordinate with infrastructure team
3. Database instance upgrade
4. Configuration deployment

## Rollback Plan

**If issues occur after deployment:**

1. **Index causes problems:**
   ```sql
   DROP INDEX CONCURRENTLY idx_sessions_lookup;
   ```
   No downtime, immediate rollback.

2. **Code changes cause issues:**
   Revert git commit and redeploy previous version.
   Rollback time: <5 minutes.

3. **Connection pool changes:**
   Revert configuration values.
   Restart application servers.
   Rollback time: ~10 minutes.

## Testing Plan

### Unit Tests
```python
def test_session_retrieval_performance():
    """Test session query completes within SLA"""
    start = time.time()
    session = SessionService.retrieve("sess_test")
    duration = time.time() - start
    
    assert duration < 0.5, f"Query took {duration}s, expected <0.5s"
    assert session is not None
    assert len(session.messages) > 0
```

### Load Tests
```bash
# Simulate peak load
artillery run --target https://api.platform.example.com \
  --config load-test-config.yml

# Test parameters:
# - 1000 concurrent users
# - 10 requests/second per user
# - Duration: 10 minutes
# - Target endpoint: GET /api/v1/sessions/{id}
```

**Success Criteria:**
- p95 latency <500ms
- Error rate <0.1%
- No connection pool exhaustion

### Integration Tests
Test complete user flow:
1. Create session
2. Send messages
3. Retrieve session
4. Verify all messages present

## Monitoring

### Metrics to Watch Post-Deployment

**Database Metrics:**
- Query latency (p50, p95, p99)
- Index usage statistics
- Connection pool utilization
- Slow query count

**Application Metrics:**
- Session retrieval success rate
- Error rate by endpoint
- Response time distribution

**Alerts:**
- Error rate >1% for 5 minutes
- p95 latency >1 second
- Connection pool >90% utilized

### Dashboard Updates

Create new Grafana dashboard: "Session Retrieval Health"
- Query performance trends
- Error rate over time
- Connection pool metrics
- Comparison pre/post fix

## Communication Plan

### Internal Communication

**Engineering Team:**
- Slack #engineering: Deployment notifications
- Stand-up: Status updates
- Post-mortem: Learnings documentation

**Support Team:**
- Email: Fix timeline and status
- Update internal KB: Troubleshooting steps
- Notify when fully resolved

### External Communication

**If customer-impacting:**
- Status page update
- Email to affected customers (Professional+)
- Post-mortem shared with Enterprise customers

**Current Status:**
"We're aware of intermittent issues with conversation history loading. A fix is being deployed and we expect resolution within 24 hours."

## Post-Mortem

**Scheduled:** October 27, 2025, 2pm EST

**Attendees:**
- Engineering team
- Platform team
- Support lead
- Product manager

**Agenda:**
1. Timeline review
2. Root cause analysis
3. What went well
4. What could improve
5. Action items

## Related Issues

- ISSUE-234: Slow session list endpoint (similar symptoms)
- ISSUE-189: Database connection pool warnings
- ISSUE-301: Peak hour performance degradation

## References

- [Database Performance Guide](https://docs.platform.example.com/database-performance)
- [Connection Pool Best Practices](https://docs.platform.example.com/connection-pools)
- [Incident Response Playbook](https://docs.platform.example.com/incident-response)

## Notes

**Update 2025-10-26:**
Solution 1 (database index) deployed successfully at 3:15am EST.
Monitoring shows 98% reduction in query time (2.3s → 45ms).
Error rate dropped from 2.8% to 0.1%.
Continuing to monitor for 48 hours before marking resolved.

**Update 2025-10-27:**
48-hour monitoring complete. Metrics stable:
- Error rate: 0.08% (within SLA)
- p95 latency: 52ms (excellent)
- No connection pool issues

Marking as **RESOLVED**. Solutions 2 and 3 moved to technical debt backlog for future optimization.

