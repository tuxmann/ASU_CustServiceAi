# Webhook Setup and Configuration Guide

## Overview

Webhooks allow your application to receive real-time notifications when events occur in the Customer Service AI platform. Instead of polling for updates, we'll push data to your server when something happens.

## Supported Events

### Conversation Events
- `conversation.started` - New conversation session created
- `conversation.message.sent` - User sends message
- `conversation.message.received` - AI response completed
- `conversation.ended` - Conversation session closed

### Agent Events
- `agent.routed` - Query routed to specific agent
- `agent.response.started` - Agent begins processing
- `agent.response.completed` - Agent finishes response

### System Events
- `session.created` - New session initialized
- `session.updated` - Session metadata changed
- `session.expired` - Session reached timeout

### Analytics Events
- `analytics.threshold.reached` - Usage threshold met
- `analytics.daily.summary` - Daily usage report (Enterprise only)

## Creating a Webhook

### Via Dashboard

1. Log into platform.example.com
2. Navigate to Settings > Webhooks
3. Click "Create Webhook"
4. Configure webhook:
   - **URL:** Your endpoint (must be HTTPS)
   - **Events:** Select events to receive
   - **Secret:** Auto-generated signing secret
   - **Active:** Toggle on/off
5. Click "Save Webhook"

### Via API

```bash
curl -X POST https://api.platform.example.com/v1/webhooks \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://your-domain.com/webhooks/csai",
    "events": ["conversation.message.received", "agent.routed"],
    "description": "Production webhook",
    "active": true
  }'
```

**Response:**
```json
{
  "id": "wh_abc123",
  "url": "https://your-domain.com/webhooks/csai",
  "secret": "whsec_def456xyz",
  "events": ["conversation.message.received", "agent.routed"],
  "created_at": "2025-10-28T10:00:00Z",
  "active": true
}
```

**Important:** Save the `secret` - it's shown only once and used for signature verification.

## Implementing Your Webhook Endpoint

### Requirements

Your webhook endpoint must:
- Accept POST requests
- Use HTTPS (required for production)
- Return 200-299 status code within 5 seconds
- Verify webhook signature
- Handle duplicate deliveries idempotently

### Python (Flask) Example

```python
import hmac
import hashlib
from flask import Flask, request, jsonify

app = Flask(__name__)
WEBHOOK_SECRET = 'whsec_def456xyz'  # From webhook creation

@app.route('/webhooks/csai', methods=['POST'])
def handle_webhook():
    # Verify signature
    signature = request.headers.get('X-CSAI-Signature')
    if not verify_signature(request.data, signature):
        return jsonify({'error': 'Invalid signature'}), 401
    
    # Parse event
    event = request.json
    event_type = event['type']
    
    # Handle different event types
    if event_type == 'conversation.message.received':
        handle_message_received(event['data'])
    elif event_type == 'agent.routed':
        handle_agent_routing(event['data'])
    else:
        print(f'Unhandled event type: {event_type}')
    
    # Always return 200
    return jsonify({'received': True}), 200

def verify_signature(payload, signature):
    expected = hmac.new(
        WEBHOOK_SECRET.encode(),
        payload,
        hashlib.sha256
    ).hexdigest()
    
    received = signature.replace('sha256=', '')
    return hmac.compare_digest(expected, received)

def handle_message_received(data):
    session_id = data['session_id']
    message = data['message']
    agent = data['agent']
    
    print(f'Session {session_id}: {agent} responded with: {message}')
    # Store in database, send notification, etc.

if __name__ == '__main__':
    app.run(port=5000)
```

### Node.js (Express) Example

```javascript
const express = require('express');
const crypto = require('crypto');

const app = express();
const WEBHOOK_SECRET = 'whsec_def456xyz';

// Use raw body for signature verification
app.use(express.json({
  verify: (req, res, buf) => {
    req.rawBody = buf.toString('utf8');
  }
}));

app.post('/webhooks/csai', (req, res) => {
  // Verify signature
  const signature = req.headers['x-csai-signature'];
  if (!verifySignature(req.rawBody, signature)) {
    return res.status(401).json({ error: 'Invalid signature' });
  }
  
  // Handle event
  const event = req.body;
  console.log(`Received event: ${event.type}`);
  
  switch (event.type) {
    case 'conversation.message.received':
      handleMessageReceived(event.data);
      break;
    case 'agent.routed':
      handleAgentRouting(event.data);
      break;
    default:
      console.log(`Unhandled event type: ${event.type}`);
  }
  
  // Acknowledge receipt
  res.status(200).json({ received: true });
});

function verifySignature(payload, signature) {
  const expected = crypto
    .createHmac('sha256', WEBHOOK_SECRET)
    .update(payload)
    .digest('hex');
  
  const received = signature.replace('sha256=', '');
  return crypto.timingSafeEqual(
    Buffer.from(expected),
    Buffer.from(received)
  );
}

function handleMessageReceived(data) {
  console.log(`Message from ${data.agent}:`, data.message);
  // Process event
}

app.listen(5000, () => {
  console.log('Webhook server running on port 5000');
});
```

## Webhook Payload Structure

### General Structure

All webhooks follow this format:
```json
{
  "id": "evt_abc123",
  "type": "conversation.message.received",
  "created_at": "2025-10-28T10:30:00Z",
  "data": {
    // Event-specific data
  }
}
```

### Event-Specific Payloads

**conversation.message.received:**
```json
{
  "id": "evt_123",
  "type": "conversation.message.received",
  "created_at": "2025-10-28T10:30:00Z",
  "data": {
    "session_id": "sess_abc",
    "message_id": "msg_def",
    "agent": "billing",
    "message": "Your account balance is $42.50",
    "user_message": "What's my balance?",
    "timestamp": "2025-10-28T10:30:00Z",
    "metadata": {
      "response_time_ms": 1250,
      "tokens_used": 45
    }
  }
}
```

**agent.routed:**
```json
{
  "id": "evt_456",
  "type": "agent.routed",
  "created_at": "2025-10-28T10:29:58Z",
  "data": {
    "session_id": "sess_abc",
    "message": "What's my balance?",
    "agent": "billing",
    "confidence": 0.95,
    "routing_time_ms": 45
  }
}
```

**session.created:**
```json
{
  "id": "evt_789",
  "type": "session.created",
  "created_at": "2025-10-28T10:29:00Z",
  "data": {
    "session_id": "sess_abc",
    "user_id": null,
    "metadata": {
      "user_agent": "Mozilla/5.0...",
      "ip_address": "192.168.1.100"
    }
  }
}
```

## Signature Verification

### Why Verify Signatures?

Signature verification ensures:
- Webhook came from our platform
- Payload wasn't tampered with
- Protects against replay attacks

### Signature Format

**Header:** `X-CSAI-Signature`
**Value:** `sha256=<hex_digest>`

### Verification Algorithm

1. Get raw request body (before parsing)
2. Compute HMAC-SHA256 hash using your secret
3. Compare with signature from header
4. Use constant-time comparison to prevent timing attacks

### Testing Signature Verification

```bash
# Generate test signature
PAYLOAD='{"type":"test","data":{}}'
SECRET='whsec_def456xyz'

SIGNATURE=$(echo -n "$PAYLOAD" | openssl dgst -sha256 -hmac "$SECRET" | cut -d' ' -f2)

# Send test webhook
curl -X POST http://localhost:5000/webhooks/csai \
  -H "Content-Type: application/json" \
  -H "X-CSAI-Signature: sha256=$SIGNATURE" \
  -d "$PAYLOAD"
```

## Webhook Retries

### Retry Logic

If your endpoint fails (non-2xx response or timeout):
1. **Immediate retry** after 5 seconds
2. **Second retry** after 15 seconds
3. **Third retry** after 1 minute
4. **Fourth retry** after 5 minutes
5. **Fifth retry** after 15 minutes
6. **Final retry** after 1 hour

After 6 failed attempts, webhook is marked as failed.

### Idempotency

**Handle duplicate deliveries:**

```python
processed_events = set()

def handle_webhook(event):
    event_id = event['id']
    
    # Check if already processed
    if event_id in processed_events:
        print(f'Duplicate event {event_id}, skipping')
        return {'received': True}, 200
    
    # Process event
    process_event(event)
    
    # Mark as processed
    processed_events.add(event_id)
    
    return {'received': True}, 200
```

**Better: Use database:**
```python
def handle_webhook(event):
    event_id = event['id']
    
    # Check database
    if WebhookEvent.objects.filter(event_id=event_id).exists():
        return {'received': True}, 200
    
    # Process and save
    with transaction.atomic():
        WebhookEvent.objects.create(event_id=event_id, processed=True)
        process_event(event)
    
    return {'received': True}, 200
```

## Testing Webhooks

### Test Mode Webhooks

Use test API keys to receive test webhooks:
```bash
curl -X POST https://api.platform.example.com/v1/webhooks \
  -H "Authorization: Bearer sk_test_xyz" \
  -d '{"url": "http://localhost:5000/webhooks", "events": ["*"]}'
```

Test webhooks will only trigger from test mode activity.

### Webhook Testing Tools

**1. ngrok (Local Development):**
```bash
# Start ngrok tunnel
ngrok http 5000

# Use provided HTTPS URL in webhook configuration
# Example: https://abc123.ngrok.io/webhooks/csai
```

**2. RequestBin:**
Create temporary endpoint at https://requestbin.com to inspect payloads.

**3. Our Test Tool:**
Dashboard > Webhooks > [Your Webhook] > Send Test Event

Select event type and send test payload to your endpoint.

### Manual Testing

**Send Test Webhook:**
```bash
# From dashboard: Webhooks > [Webhook] > Send Test
# Or via API:
curl -X POST https://api.platform.example.com/v1/webhooks/wh_abc123/test \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d '{"event_type": "conversation.message.received"}'
```

## Monitoring Webhooks

### Webhook Dashboard

View webhook health:
- Settings > Webhooks > [Your Webhook] > Delivery Log

**Metrics:**
- Total deliveries attempted
- Success rate (2xx responses)
- Average response time
- Recent failures

### Delivery Log

See last 100 deliveries:
- Timestamp
- Event type
- HTTP status code
- Response time
- Retry attempt number

**Inspect Failed Delivery:**
Click on failed delivery to see:
- Full payload sent
- Error response received
- Retry schedule

### Alerts

Configure alerts for webhook failures:
Settings > Webhooks > [Webhook] > Alerts

**Alert Triggers:**
- 3 consecutive failures
- Success rate drops below 95%
- Average response time > 3 seconds

**Notification Methods:**
- Email
- Slack
- PagerDuty (Enterprise)

## Security Best Practices

### 1. Always Use HTTPS

Production webhooks must use HTTPS. We'll reject HTTP URLs.

### 2. Verify Signatures

Never trust webhook payload without signature verification.

### 3. Validate Event Types

```python
EXPECTED_EVENTS = ['conversation.message.received', 'agent.routed']

def handle_webhook(event):
    if event['type'] not in EXPECTED_EVENTS:
        logger.warning(f'Unexpected event type: {event["type"]}')
        return {'received': True}, 200  # Still acknowledge
```

### 4. Implement Rate Limiting

Protect your endpoint from abuse:
```python
from flask_limiter import Limiter

limiter = Limiter(app, key_func=lambda: 'webhook')

@app.route('/webhooks/csai', methods=['POST'])
@limiter.limit("100/minute")
def handle_webhook():
    # ...
```

### 5. Use IP Whitelist (Enterprise)

Enterprise customers can restrict webhooks to come from our IP ranges:
- 54.239.28.0/24
- 52.94.133.0/24
- 54.240.217.0/24

```nginx
# Nginx example
location /webhooks/ {
    allow 54.239.28.0/24;
    allow 52.94.133.0/24;
    deny all;
    
    proxy_pass http://backend;
}
```

### 6. Rotate Secrets Regularly

Rotate webhook secrets every 90 days:
1. Generate new webhook with new secret
2. Update your application to use new secret
3. Delete old webhook after verification

## Troubleshooting

### Webhooks Not Received

**Check:**
1. Webhook is active (Settings > Webhooks)
2. Events are selected (must subscribe to specific events)
3. Endpoint is reachable (test with curl)
4. Firewall allows incoming webhooks
5. Correct HTTP status returned (200-299)

### Signature Verification Fails

**Common Issues:**
- Using parsed JSON instead of raw body
- Wrong secret (copied incorrectly)
- Extra whitespace in secret
- Character encoding issues

**Debug:**
```python
# Log what you're comparing
def verify_signature(payload, signature):
    expected = hmac.new(SECRET.encode(), payload, hashlib.sha256).hexdigest()
    received = signature.replace('sha256=', '')
    
    print(f'Expected: {expected}')
    print(f'Received: {received}')
    print(f'Match: {expected == received}')
    
    return hmac.compare_digest(expected, received)
```

### Webhook Timeouts

If your endpoint takes >5 seconds:
- Acknowledge immediately (return 200)
- Process asynchronously (queue, background job)

```python
from celery import Celery

celery = Celery('tasks')

@app.route('/webhooks/csai', methods=['POST'])
def handle_webhook():
    # Verify signature
    if not verify_signature(request.data, request.headers['X-CSAI-Signature']):
        return jsonify({'error': 'Invalid signature'}), 401
    
    # Queue for processing
    process_webhook.delay(request.json)
    
    # Immediate acknowledgment
    return jsonify({'received': True}), 200

@celery.task
def process_webhook(event):
    # Process event asynchronously
    # This can take as long as needed
    pass
```

### High Failure Rate

If many webhooks fail:
1. Check server logs for errors
2. Verify endpoint is publicly accessible
3. Check response times (must be <5s)
4. Ensure idempotency (handling retries)
5. Monitor server resource usage

## FAQ

**Q: Can I use the same endpoint for multiple webhooks?**
Yes, but you'll need to differentiate by checking event types or use query parameters.

**Q: What's the maximum payload size?**
Typically <100KB. Larger data should be fetched via API using IDs in webhook.

**Q: Can webhooks be sent to internal/private endpoints?**
No, webhooks must be publicly accessible. For internal systems, use a public proxy that forwards internally.

**Q: How long are webhook delivery logs retained?**
- Starter: 7 days
- Professional: 30 days
- Enterprise: 90 days

**Q: Can I pause webhooks temporarily?**
Yes, toggle "Active" to off in webhook settings. Toggle back on to resume.

**Q: What if my endpoint is down during an event?**
We'll retry up to 6 times over ~1 hour. If all retries fail, you'll need to poll the API for missed events.

**Q: Can I filter events (e.g., only certain sessions)?**
Not directly. Receive all events and filter in your endpoint. Enterprise customers can contact support for custom filtering.

## Additional Resources

**Documentation:**
https://docs.platform.example.com/webhooks

**Webhook Inspector:**
https://platform.example.com/webhooks/inspector

**Example Implementations:**
https://github.com/example/webhook-examples

**Support:**
webhooks@example.com

