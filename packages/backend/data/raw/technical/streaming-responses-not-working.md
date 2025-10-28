# Streaming Responses Not Working - Troubleshooting Guide

## Problem Description

The AI assistant's responses should appear word-by-word (streaming/typewriter effect), but instead:
- Entire response appears at once
- No response appears at all
- Response appears after long delay
- Streaming stops mid-response
- Browser shows loading indefinitely

## Understanding Streaming

### How Our Streaming Works

**Technology:** Server-Sent Events (SSE)

**Flow:**
1. Client sends message via POST /api/v1/chat
2. Server opens SSE connection
3. Server sends response in chunks: `data: {"token": "Hello"}\n\n`
4. Client receives and displays each token immediately
5. Server sends final event: `data: {"type": "done"}\n\n`
6. Connection closes

**Event Format:**
```
data: {"type": "routing", "agent": "billing"}\n\n
data: {"type": "token", "content": "Your "}\n\n
data: {"type": "token", "content": "account "}\n\n
data: {"type": "token", "content": "balance "}\n\n
data: {"type": "done"}\n\n
```

## Common Causes and Solutions

### 1. Network/Proxy Blocking SSE

**Symptom:**
- Works on home network, fails at office
- Initial request succeeds, but no streaming
- Browser console: "EventSource failed" or "net::ERR_INCOMPLETE_CHUNKED_ENCODING"

**Cause:**
Corporate proxies, firewalls, or antivirus software may block SSE connections or buffer responses.

**Solution A: Check Proxy Settings**
```bash
# Check if proxy is interfering
curl -N https://api.platform.example.com/v1/chat \
  -H "Authorization: Bearer YOUR_KEY" \
  -H "Accept: text/event-stream" \
  -d '{"message": "test"}'

# -N disables buffering
# Should see incremental output
```

**Solution B: Request IT Whitelist**
Ask IT to whitelist:
- Domain: `*.platform.example.com`
- Content-Type: `text/event-stream`
- Connection: `keep-alive`
- Disable response buffering for this domain

**Solution C: Fall Back to Polling**
```javascript
// Feature detection
const supportsSSE = typeof EventSource !== 'undefined';

if (supportsSSE) {
  // Use SSE streaming
  useStreaming();
} else {
  // Fall back to polling
  usePolling();
}
```

### 2. Browser Not Processing SSE Events

**Symptom:**
- Network tab shows data received
- Events not appearing in UI
- No JavaScript errors

**Cause:**
EventSource not properly handling events or incorrect event parsing.

**Check EventSource Setup:**
```javascript
const eventSource = new EventSource('/api/v1/chat-stream?session_id=123');

// Must attach event listeners BEFORE connection opens
eventSource.onmessage = (event) => {
  console.log('Received:', event.data);
  const data = JSON.parse(event.data);
  handleStreamToken(data);
};

eventSource.onerror = (error) => {
  console.error('SSE Error:', error);
  eventSource.close();
};

// Common mistake: Attaching listeners after connection established
// WRONG:
setTimeout(() => {
  eventSource.onmessage = handler;  // Too late!
}, 100);
```

**Correct Implementation:**
```javascript
function setupStreaming(sessionId, message) {
  const url = new URL('/api/v1/chat', API_BASE_URL);
  url.searchParams.set('session_id', sessionId);
  url.searchParams.set('message', encodeURIComponent(message));
  
  const eventSource = new EventSource(url.toString());
  
  eventSource.addEventListener('token', (event) => {
    const data = JSON.parse(event.data);
    appendToMessage(data.content);
  });
  
  eventSource.addEventListener('done', () => {
    eventSource.close();
    markMessageComplete();
  });
  
  eventSource.onerror = (error) => {
    console.error('Streaming error:', error);
    eventSource.close();
    showErrorMessage('Streaming failed');
  };
  
  return eventSource;
}
```

### 3. CORS Issues

**Symptom:**
- Console error: "CORS policy: No 'Access-Control-Allow-Origin' header"
- Preflight OPTIONS request fails
- Works with curl, fails in browser

**Cause:**
Cross-origin request without proper CORS headers.

**Check CORS Headers:**
```bash
curl -I https://api.platform.example.com/v1/chat \
  -H "Origin: http://localhost:3000"

# Should see:
# Access-Control-Allow-Origin: *
# (or specific origin)
```

**Frontend Solution:**
Ensure credentials are handled correctly:
```javascript
// If using cookies/credentials
const eventSource = new EventSource(url, {
  withCredentials: true
});

// Modern browsers with fetch for SSE alternative
fetch(url, {
  headers: {
    'Accept': 'text/event-stream',
  },
  credentials: 'include',  // If needed
});
```

**If You Control Backend:**
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 4. Response Buffering

**Symptom:**
- All tokens arrive at once after delay
- No incremental display
- curl shows immediate streaming, browser doesn't

**Cause:**
Middleware, reverse proxy, or CDN buffering the response.

**Check for Buffering:**
```bash
# Test with curl (no buffering)
time curl -N https://api.platform.example.com/v1/chat \
  -H "Authorization: Bearer YOUR_KEY" \
  -d '{"message": "test"}'

# Should see output immediately, not after delay
```

**Server-Side Fix (if you control backend):**
```python
from fastapi.responses import StreamingResponse

async def stream_response():
    async for chunk in generate_response():
        yield f"data: {json.dumps(chunk)}\n\n"
        # Force flush
        await asyncio.sleep(0)  # Yield control to send buffer

@app.post("/chat")
async def chat(message: str):
    return StreamingResponse(
        stream_response(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # Disable nginx buffering
        }
    )
```

**Nginx Configuration:**
```nginx
location /api/ {
    proxy_pass http://backend;
    proxy_buffering off;
    proxy_cache off;
    proxy_set_header Connection '';
    proxy_http_version 1.1;
    chunked_transfer_encoding off;
}
```

### 5. Content-Type Mismatch

**Symptom:**
- Browser treats response as JSON instead of event-stream
- EventSource constructor fails
- Console: "Content type must be text/event-stream"

**Check Content-Type:**
```bash
curl -I https://api.platform.example.com/v1/chat

# Must see:
Content-Type: text/event-stream
```

**Frontend Fix:**
```javascript
// Explicitly request event-stream
fetch(url, {
  headers: {
    'Accept': 'text/event-stream',
    'Content-Type': 'application/json',
  },
});

// Or use EventSource (automatically sets Accept header)
const es = new EventSource(url);
```

### 6. Mobile Browser Limitations

**Symptom:**
- Works on desktop, fails on mobile
- Works in some mobile browsers, not others
- iOS Safari specific issue

**Cause:**
Some mobile browsers have limited or buggy SSE support.

**Check Browser Support:**
```javascript
if (typeof EventSource === 'undefined') {
  console.warn('EventSource not supported');
  // Fall back to polling or WebSocket
}
```

**Polyfill Option:**
```html
<!-- Add polyfill for older browsers -->
<script src="https://cdn.jsdelivr.net/npm/event-source-polyfill@1.0.31/src/eventsource.min.js"></script>
```

**Alternative: Fallback to Polling:**
```javascript
async function pollForResponse(sessionId, messageId) {
  let complete = false;
  
  while (!complete) {
    const response = await fetch(`/api/v1/messages/${messageId}`);
    const data = await response.json();
    
    if (data.status === 'streaming') {
      updateMessage(data.content);
    } else if (data.status === 'complete') {
      updateMessage(data.content);
      complete = true;
    }
    
    await sleep(500);  // Poll every 500ms
  }
}
```

### 7. EventSource Connection Limit

**Symptom:**
- First few streams work, then stop
- Console error: "EventSource connection limit exceeded"
- Multiple tabs open

**Cause:**
Browsers limit EventSource connections (typically 6 per domain).

**Solution:**
Close EventSource when done:
```javascript
function sendMessage(message) {
  const es = new EventSource(`/api/chat?message=${message}`);
  
  es.addEventListener('done', () => {
    es.close();  // IMPORTANT: Always close
  });
  
  es.onerror = () => {
    es.close();  // Also close on error
  };
  
  // Timeout safety
  setTimeout(() => {
    if (es.readyState !== EventSource.CLOSED) {
      es.close();
    }
  }, 60000);  // 60 second max
}
```

**Reuse Connections:**
```javascript
// Don't create new EventSource for every message
let globalEventSource = null;

function ensureConnection() {
  if (!globalEventSource || globalEventSource.readyState === EventSource.CLOSED) {
    globalEventSource = new EventSource('/api/stream');
    setupListeners(globalEventSource);
  }
  return globalEventSource;
}
```

### 8. Firewall/Antivirus Interference

**Symptom:**
- Works for some users, not others
- Fails on specific machines
- Browser shows security warning

**Common Culprits:**
- Norton, McAfee, Kaspersky
- Windows Defender Firewall
- Corporate endpoint protection
- VPN software

**Diagnostic:**
```bash
# Test with antivirus disabled temporarily
# WARNING: Only do this for testing!

# Windows: Disable Windows Defender Firewall temporarily
# Or add exception for your browser

# Check if VPN is interfering
# Disconnect VPN and test
```

**Solution:**
Add exceptions for:
- Browser executable (chrome.exe, firefox.exe)
- Domain: platform.example.com
- Allow outbound connections on port 443

## Debugging Streaming

### Browser DevTools

**Network Tab:**
1. Open DevTools (F12)
2. Go to Network tab
3. Filter by "event-stream" or search for "/chat"
4. Click on the request
5. Go to "Messages" or "EventStream" tab (Chrome)

**What to Look For:**
- Status: Should be 200 OK
- Type: text/event-stream
- Size: Should increase over time
- Messages: Should see incoming events

**Red Flags:**
- Status 4xx/5xx: API error
- Type: application/json: Wrong content type
- Size: Static: No streaming occurring
- No messages: Events not being sent

### Console Logging

**Debug Event Reception:**
```javascript
const es = new EventSource(url);

es.onopen = () => {
  console.log('SSE connection opened');
};

es.onmessage = (event) => {
  console.log('Raw event:', event);
  console.log('Event data:', event.data);
  
  try {
    const parsed = JSON.parse(event.data);
    console.log('Parsed:', parsed);
  } catch (e) {
    console.error('Failed to parse event:', e);
  }
};

es.onerror = (error) => {
  console.error('SSE error:', error);
  console.log('ReadyState:', es.readyState);
  // 0 = CONNECTING, 1 = OPEN, 2 = CLOSED
};
```

### Test with curl

**Verify Server is Streaming:**
```bash
# -N disables buffering
curl -N "https://api.platform.example.com/v1/chat" \
  -H "Authorization: Bearer YOUR_KEY" \
  -H "Accept: text/event-stream" \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello", "session_id": "test"}'

# Should see incremental output:
data: {"type":"routing","agent":"billing"}

data: {"type":"token","content":"Your"}

data: {"type":"token","content":" account"}

# Not all at once!
```

**If curl doesn't stream:**
Server-side issue. Contact support.

**If curl streams but browser doesn't:**
Client-side or proxy issue.

### Alternative: Fetch with ReadableStream

**Modern Alternative to EventSource:**
```javascript
async function streamWithFetch(message) {
  const response = await fetch('/api/v1/chat', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ message }),
  });
  
  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  
  while (true) {
    const { done, value } = await reader.read();
    
    if (done) break;
    
    const chunk = decoder.decode(value);
    const lines = chunk.split('\n');
    
    for (const line of lines) {
      if (line.startsWith('data: ')) {
        const data = JSON.parse(line.slice(6));
        handleStreamData(data);
      }
    }
  }
}
```

## Platform-Specific Issues

### Next.js API Routes

**Common Issue:**
Next.js API routes may buffer responses by default.

**Solution:**
```typescript
// pages/api/chat.ts
import type { NextApiRequest, NextApiResponse } from 'next';

export default async function handler(
  req: NextApiRequest,
  res: NextApiResponse
) {
  // Set headers for streaming
  res.setHeader('Content-Type', 'text/event-stream');
  res.setHeader('Cache-Control', 'no-cache, no-transform');
  res.setHeader('Connection', 'keep-alive');
  
  // Important: Write immediately to establish connection
  res.write('data: {"type":"connected"}\n\n');
  
  // Stream response
  for await (const chunk of generateResponse()) {
    res.write(`data: ${JSON.stringify(chunk)}\n\n`);
  }
  
  res.write('data: {"type":"done"}\n\n');
  res.end();
}

// Disable default body parsing
export const config = {
  api: {
    responseLimit: false,
  },
};
```

### React Strict Mode

**Issue:**
React 18 Strict Mode causes double-mounting in development, potentially creating duplicate EventSource connections.

**Solution:**
```javascript
useEffect(() => {
  const es = new EventSource(url);
  
  // Setup listeners
  es.onmessage = handler;
  
  // Cleanup function
  return () => {
    es.close();
  };
}, [url]);  // Dependencies
```

### Vue.js

**Common Issue:**
Reactivity system may not update UI with streaming tokens.

**Solution:**
```javascript
export default {
  data() {
    return {
      message: '',
      eventSource: null,
    };
  },
  methods: {
    startStreaming() {
      this.eventSource = new EventSource(url);
      
      this.eventSource.onmessage = (event) => {
        const data = JSON.parse(event.data);
        // Use $nextTick to ensure reactivity
        this.$nextTick(() => {
          this.message += data.content;
        });
      };
    },
  },
  beforeUnmount() {
    if (this.eventSource) {
      this.eventSource.close();
    }
  },
};
```

## Error Messages

### "Failed to construct 'EventSource': The URL's scheme must be HTTP or HTTPS"

**Cause:** Using relative URL instead of absolute

**Fix:**
```javascript
// Wrong
const es = new EventSource('/api/chat');

// Right
const es = new EventSource('https://api.platform.example.com/api/chat');

// Or construct from environment
const baseURL = process.env.NEXT_PUBLIC_API_URL;
const es = new EventSource(`${baseURL}/api/chat`);
```

### "EventSource's response has a MIME type ('application/json') that is not 'text/event-stream'"

**Cause:** Server returning wrong content type

**Check API Response:**
```bash
curl -I https://api.platform.example.com/v1/chat
# Should see: Content-Type: text/event-stream
```

**Contact support if incorrect.**

### "NetworkError: EventSource failed"

**Cause:** Multiple possible issues
- Network connectivity
- Firewall/proxy blocking
- CORS error
- Server error (500)

**Debug:**
1. Check Network tab for HTTP status
2. Check Console for CORS errors
3. Test with curl
4. Try from different network

### "TypeError: Cannot read property 'onmessage' of undefined"

**Cause:** EventSource not supported or failed to create

**Fix:**
```javascript
if (typeof EventSource === 'undefined') {
  alert('Your browser does not support real-time streaming. Please upgrade your browser.');
  // Fall back to polling
  usePollingMode();
} else {
  try {
    const es = new EventSource(url);
    // ...
  } catch (error) {
    console.error('Failed to create EventSource:', error);
    usePollingMode();
  }
}
```

## Getting Help

**Still Having Issues?**

1. **Check our Status Page:**
   https://status.platform.example.com

2. **Review Documentation:**
   https://docs.platform.example.com/streaming

3. **Search Community Forum:**
   https://community.platform.example.com

4. **Contact Support:**
   - Email: support@example.com
   - Include:
     - Browser/version
     - Network environment (home/office/mobile)
     - Console errors (screenshot)
     - Network tab screenshot
     - curl test results

**Pro Tip:**
Record a screen capture showing the issue. This helps support diagnose faster.

## Additional Resources

**Sample Code:**
- GitHub: https://github.com/example/csai-streaming-examples
- CodeSandbox: https://codesandbox.io/examples/sse-chat

**Browser Compatibility:**
- https://caniuse.com/eventsource
- All modern browsers support EventSource
- IE11 requires polyfill

**Specifications:**
- SSE Spec: https://html.spec.whatwg.org/multipage/server-sent-events.html
- MDN EventSource: https://developer.mozilla.org/en-US/docs/Web/API/EventSource

