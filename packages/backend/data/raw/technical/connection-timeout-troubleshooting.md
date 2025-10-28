# Troubleshooting Connection Timeouts

## Symptoms

- Requests hang indefinitely without response
- Browser shows "ERR_CONNECTION_TIMED_OUT"
- API requests timeout after 30-60 seconds
- Intermittent "Server not responding" errors
- Chat interface freezes during message streaming

## Common Causes

### 1. Network Connectivity Issues

**Check Your Internet Connection:**
```bash
# Test basic connectivity
ping platform.example.com

# Test DNS resolution
nslookup platform.example.com

# Trace route to our servers
traceroute platform.example.com
```

**Expected Results:**
- Ping should show <200ms response time
- DNS should resolve to our IP addresses
- Traceroute should complete without excessive hops

**If Ping Fails:**
- Check your internet connection
- Restart your router/modem
- Try from different network (mobile hotspot)
- Contact your ISP if persistent

### 2. Firewall or Proxy Blocking

**Corporate Firewalls:**
Many corporate networks block WebSocket connections or Server-Sent Events (SSE) used for streaming.

**Symptoms:**
- Works on home network, fails at office
- Initial page loads fine, streaming fails
- Error occurs exactly after SSE connection attempt

**Resolution:**
Ask your IT department to whitelist:
- Domain: `*.platform.example.com`
- Ports: 443 (HTTPS), 80 (HTTP)
- Protocols: HTTP, HTTPS, WebSocket, SSE

**Testing Proxy Settings:**
```bash
# Check if proxy is set
echo $HTTP_PROXY
echo $HTTPS_PROXY

# Test without proxy
export HTTP_PROXY=""
export HTTPS_PROXY=""
curl https://api.platform.example.com/health
```

### 3. API Rate Limiting

**If you hit rate limits, requests may queue and timeout:**

**Check Rate Limit Headers:**
```bash
curl -I https://api.platform.example.com/v1/chat \
  -H "Authorization: Bearer YOUR_API_KEY"

# Look for:
# X-RateLimit-Remaining: 0
# X-RateLimit-Reset: 1698789600
```

**Resolution:**
- Wait for rate limit reset
- Implement request throttling
- Upgrade plan for higher limits
- Use exponential backoff retry logic

### 4. Server-Side Timeout

**Long-Running Requests:**
Queries requiring extensive document retrieval or processing may timeout.

**Default Timeouts:**
- HTTP request timeout: 30 seconds
- SSE streaming timeout: 60 seconds
- WebSocket idle timeout: 5 minutes

**Resolution:**
- Break complex queries into smaller parts
- Upgrade to plan with longer timeouts (Enterprise)
- Optimize knowledge base for faster retrieval
- Contact support to increase timeout limits

### 5. Client-Side Timeout Configuration

**Check Your Code's Timeout Settings:**

**JavaScript/Fetch:**
```javascript
// Too short timeout
const controller = new AbortController();
setTimeout(() => controller.abort(), 5000); // 5 seconds

fetch(url, { signal: controller.signal })
  .catch(err => console.error('Timeout!'));

// Recommended timeout for streaming
const controller = new AbortController();
setTimeout(() => controller.abort(), 60000); // 60 seconds
```

**Python Requests:**
```python
import requests

# Too short
response = requests.post(url, timeout=5)  # 5 seconds

# Recommended
response = requests.post(url, timeout=30)  # 30 seconds
response = requests.post(url, timeout=(10, 60))  # Connect: 10s, Read: 60s
```

**Axios:**
```javascript
axios.post(url, data, {
  timeout: 30000, // 30 seconds
});
```

## Diagnostic Steps

### Step 1: Identify the Failure Point

**Where does the timeout occur?**

**A. Page Load (Before API Calls)**
- Problem: Network/DNS issue
- Solution: Check internet connection, DNS settings

**B. During API Request (Before Response Starts)**
- Problem: Server unreachable, firewall, or rate limit
- Solution: Check firewall, rate limits, API status

**C. During Streaming Response**
- Problem: Connection interrupted, SSE issue
- Solution: Check proxy/firewall SSE support

**D. Specific Endpoints Only**
- Problem: Server-side issue with endpoint
- Solution: Check status page, report to support

### Step 2: Test with curl

**Basic Connectivity:**
```bash
# Health check (should respond instantly)
curl -v https://api.platform.example.com/health

# Expected: 200 OK with {"status": "healthy"}
```

**Authenticated Request:**
```bash
# Test API endpoint
curl -X POST https://api.platform.example.com/v1/chat \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"message": "test", "session_id": "test_001"}' \
  -v \
  --max-time 30

# -v: Verbose output
# --max-time 30: 30-second timeout
```

**Expected Output:**
```
< HTTP/2 200
< content-type: application/json
< x-ratelimit-remaining: 49
...
{"response": "..."}
```

**If Timeout Occurs:**
Look for where it hangs:
- Before "Connected to..." → DNS issue
- After "Connected", before "Trying..." → Firewall
- After several seconds of waiting → Server overload or rate limit

### Step 3: Check Browser Developer Tools

**Open DevTools (F12) → Network Tab:**

1. Reload page or trigger API call
2. Find failed request
3. Check "Timing" tab

**Timing Breakdown:**
- **Queued:** Time waiting in browser queue
- **Stalled:** Waiting for available connection
- **DNS Lookup:** Time to resolve domain
- **Initial Connection:** TCP handshake
- **SSL/TLS:** HTTPS handshake
- **Waiting (TTFB):** Time to first byte from server
- **Content Download:** Receiving response

**Diagnosis:**
- High "DNS Lookup" → DNS issue
- High "Initial Connection" → Network/firewall
- High "SSL/TLS" → Certificate issue
- High "Waiting" → Server processing or rate limit
- Never completes → Timeout occurred

### Step 4: Test from Different Networks

**Isolate Network-Specific Issues:**

1. **Try from mobile hotspot** (bypasses corporate firewall)
   - Works → Corporate firewall/proxy issue
   - Fails → Not network-specific

2. **Try from different location** (home vs. office)
   - Works at home, fails at office → Corporate network issue
   - Fails everywhere → Check API status page

3. **Try from different device**
   - Works on other device → Device-specific (firewall, antivirus)
   - Fails on all devices → Network or account issue

### Step 5: Review API Status

**Check Status Page:**
https://status.platform.example.com

**Look For:**
- Ongoing incidents
- Scheduled maintenance
- Historical uptime
- Current response times

**Subscribe to Updates:**
Get notified of incidents via email, SMS, or Slack.

## Resolution Strategies

### Quick Fixes

**1. Increase Client Timeout**
```javascript
// Before
fetch(url, { timeout: 5000 })

// After
fetch(url, { timeout: 30000 })
```

**2. Implement Retry Logic**
```python
import time
import requests

def api_call_with_retry(url, max_retries=3):
    for attempt in range(max_retries):
        try:
            response = requests.post(url, timeout=30)
            return response
        except requests.Timeout:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # Exponential backoff
                print(f"Timeout. Retrying in {wait_time}s...")
                time.sleep(wait_time)
            else:
                raise
```

**3. Use Shorter Queries**
```javascript
// Instead of one complex query
"Explain all pricing plans, payment methods, refund policies, and enterprise options"

// Break into separate queries
"What pricing plans do you offer?"
"What payment methods are accepted?"
"What is your refund policy?"
```

**4. Check for Browser Extensions**
Disable ad blockers, privacy extensions temporarily:
- uBlock Origin
- Privacy Badger
- Browser VPN extensions
- Antivirus browser extensions

### Long-Term Solutions

**1. Implement Connection Pooling**
```python
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

session = requests.Session()
retries = Retry(total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])
adapter = HTTPAdapter(max_retries=retries, pool_connections=10, pool_maxsize=20)
session.mount('https://', adapter)

# Use session instead of requests
response = session.post(url, data=data, timeout=30)
```

**2. Add Timeout Monitoring**
```javascript
const startTime = Date.now();

fetch(url, { timeout: 30000 })
  .then(response => {
    const duration = Date.now() - startTime;
    console.log(`Request completed in ${duration}ms`);
    
    if (duration > 10000) {
      // Log slow requests for monitoring
      trackSlowRequest(url, duration);
    }
    
    return response.json();
  })
  .catch(error => {
    if (error.name === 'AbortError') {
      console.error(`Request timeout after ${Date.now() - startTime}ms`);
      trackTimeout(url);
    }
  });
```

**3. Implement Health Checks**
```javascript
// Periodic health check
async function checkApiHealth() {
  try {
    const response = await fetch('https://api.platform.example.com/health', {
      timeout: 5000
    });
    
    if (!response.ok) {
      showOfflineWarning();
    }
  } catch (error) {
    showOfflineWarning();
  }
}

// Check every 60 seconds
setInterval(checkApiHealth, 60000);
```

**4. Use Circuit Breaker Pattern**
```python
class CircuitBreaker:
    def __init__(self, failure_threshold=5, timeout=60):
        self.failure_count = 0
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.last_failure_time = None
        self.state = 'closed'  # closed, open, half-open
    
    def call(self, func, *args, **kwargs):
        if self.state == 'open':
            if time.time() - self.last_failure_time > self.timeout:
                self.state = 'half-open'
            else:
                raise Exception("Circuit breaker is open")
        
        try:
            result = func(*args, **kwargs)
            self.failure_count = 0
            self.state = 'closed'
            return result
        except Exception as e:
            self.failure_count += 1
            self.last_failure_time = time.time()
            
            if self.failure_count >= self.failure_threshold:
                self.state = 'open'
            
            raise e

# Usage
breaker = CircuitBreaker()
response = breaker.call(requests.post, url, timeout=30)
```

## Platform-Specific Issues

### Frontend (Next.js) Timeouts

**Common Issue:** Dev server slower than production

**Symptoms:**
- Works in production, slow in development
- Hot reload causes connection drops
- API routes timeout in dev mode

**Solutions:**
```javascript
// next.config.js
module.exports = {
  // Increase timeout for API routes
  experimental: {
    proxyTimeout: 60000, // 60 seconds
  },
  
  // Disable API route caching during dev
  onDemandEntries: {
    maxInactiveAge: 60 * 60 * 1000,
    pagesBufferLength: 5,
  },
};
```

### Backend (Python/FastAPI) Timeouts

**Increase Uvicorn Timeout:**
```bash
# Command line
uvicorn main:app --timeout-keep-alive 60

# Or in code
import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        timeout_keep_alive=60,
        timeout_graceful_shutdown=30,
    )
```

**Database Query Timeouts:**
```python
# SQLAlchemy
from sqlalchemy import create_engine

engine = create_engine(
    "postgresql://...",
    connect_args={
        "connect_timeout": 10,
        "command_timeout": 30,
    }
)
```

### Mobile App Timeouts

**iOS (Swift):**
```swift
let config = URLSessionConfiguration.default
config.timeoutIntervalForRequest = 30
config.timeoutIntervalForResource = 60

let session = URLSession(configuration: config)
```

**Android (Kotlin):**
```kotlin
val client = OkHttpClient.Builder()
    .connectTimeout(10, TimeUnit.SECONDS)
    .readTimeout(30, TimeUnit.SECONDS)
    .writeTimeout(30, TimeUnit.SECONDS)
    .build()
```

## Monitoring and Alerting

### Client-Side Monitoring

**Track Timeout Rates:**
```javascript
class ApiMonitor {
  constructor() {
    this.timeouts = 0;
    this.successes = 0;
  }
  
  async trackRequest(promise) {
    try {
      const result = await promise;
      this.successes++;
      return result;
    } catch (error) {
      if (error.name === 'AbortError') {
        this.timeouts++;
        this.reportTimeout();
      }
      throw error;
    }
  }
  
  reportTimeout() {
    const rate = this.timeouts / (this.timeouts + this.successes);
    
    if (rate > 0.1) {  // >10% timeout rate
      console.error(`High timeout rate: ${(rate * 100).toFixed(1)}%`);
      // Send to analytics, show user warning, etc.
    }
  }
}

const monitor = new ApiMonitor();
monitor.trackRequest(fetch(url, options));
```

### Server-Side Monitoring

**Log Slow Requests:**
```python
import time
from fastapi import Request

@app.middleware("http")
async def log_slow_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    duration = time.time() - start_time
    
    if duration > 5.0:  # >5 seconds
        logger.warning(
            f"Slow request: {request.method} {request.url.path} "
            f"took {duration:.2f}s"
        )
    
    return response
```

## When to Contact Support

**Contact support if:**
- Timeouts persist after trying solutions above
- Only specific endpoints timeout
- Timeout rate suddenly increases
- Timeouts occur even with increased client timeouts
- Error messages indicate server-side issue

**Include in Support Request:**
1. Account email/ID
2. Timestamp of timeouts (with timezone)
3. Endpoint(s) affected
4. Request/response examples (curl command)
5. Network diagnostic results (ping, traceroute)
6. Client timeout settings
7. Browser/platform information

**Support Channels:**
- Email: support@example.com
- Live Chat: Available in dashboard (Professional+)
- Phone: 1-800-555-CSAI (Enterprise only)

**Response Times:**
- Starter: 24-48 hours
- Professional: 4-8 hours
- Enterprise: 1-2 hours

## Additional Resources

**Documentation:**
- API Documentation: https://api.platform.example.com/docs
- Status Page: https://status.platform.example.com
- System Requirements: https://docs.platform.example.com/requirements

**Community:**
- Developer Forum: https://community.platform.example.com
- GitHub Issues: https://github.com/example/csai-issues
- Stack Overflow: Tag `customer-service-ai`

**Monitoring Tools:**
- Uptime Robot: Monitor API availability
- Pingdom: Track response times
- New Relic/Datadog: APM integration available

