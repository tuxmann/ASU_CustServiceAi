# API Authentication Guide

## Overview

The Customer Service AI Platform API uses API key authentication for secure programmatic access. This guide covers how to create, manage, and use API keys.

## Authentication Methods

### API Key Authentication

**Primary Method:** Bearer token authentication using API keys

**Header Format:**
```
Authorization: Bearer YOUR_API_KEY_HERE
```

**Example Request:**
```bash
curl -X POST https://api.platform.example.com/v1/chat \
  -H "Authorization: Bearer sk_live_abc123def456" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "sess_12345",
    "message": "What are your business hours?"
  }'
```

### API Key Types

**Test Keys (sk_test_...):**
- For development and testing
- Separate data environment from production
- No charges for usage
- Rate limited to 10 requests/minute

**Live Keys (sk_live_...):**
- For production use
- Charges apply to your account
- Full rate limits based on plan
- Must be kept secure

## Creating API Keys

### Via Dashboard

1. Log into platform.example.com
2. Navigate to Settings > API Keys
3. Click "Create New API Key"
4. Enter descriptive name (e.g., "Production Server", "Mobile App")
5. Select environment (Test or Live)
6. Set permissions (Read-only, Read-Write, Admin)
7. Click "Generate Key"
8. **Copy key immediately** (shown only once)

### Key Permissions

**Read-Only:**
- GET requests only
- Retrieve sessions and messages
- View analytics data
- Cannot send queries or modify data

**Read-Write:**
- All GET and POST requests
- Send chat messages
- Create and modify sessions
- Standard operational use

**Admin:**
- Full API access including DELETE
- Manage knowledge base
- Configure settings
- Restricted to administrators

## Managing API Keys

### Viewing Active Keys

**Dashboard View Shows:**
- Key name/description
- Key prefix (sk_live_abc1...)
- Creation date
- Last used date
- Permission level
- Status (Active, Inactive)

**Security Note:** Full API keys are never displayed after initial creation.

### Rotating Keys

**Best Practice:** Rotate keys every 90 days

**Rotation Process:**
1. Create new API key with same permissions
2. Update your application to use new key
3. Test thoroughly in staging environment
4. Deploy to production
5. Monitor for 24-48 hours
6. Delete old key once confirmed working

**Zero-Downtime Rotation:**
Both keys work simultaneously during rotation period.

### Revoking Keys

**Immediate Revocation:**
1. Go to Settings > API Keys
2. Click "Revoke" next to key
3. Confirm revocation
4. Key becomes invalid immediately

**What Happens:**
- All requests with revoked key return 401 Unauthorized
- Key cannot be reactivated (must create new key)
- Audit log records revocation event

**When to Revoke:**
- Key accidentally exposed publicly
- Employee with key access leaves company
- Compromised security
- Decommissioned application
- Suspected unauthorized use

## API Key Security

### Best Practices

**DO:**
- Store keys in environment variables, not code
- Use secret management tools (AWS Secrets Manager, HashiCorp Vault)
- Implement key rotation schedule
- Use different keys for different environments
- Monitor key usage patterns
- Restrict key permissions to minimum necessary

**DON'T:**
- Commit keys to version control (Git, SVN)
- Share keys via email or messaging
- Use production keys in development
- Hardcode keys in client-side code
- Share keys across multiple projects
- Use same key for all environments

### Environment Variables

**Server-Side (.env file):**
```bash
# Never commit this file to version control
CSAI_API_KEY=sk_live_abc123def456
CSAI_API_URL=https://api.platform.example.com/v1
```

**Access in Code:**
```python
# Python example
import os
api_key = os.getenv('CSAI_API_KEY')

# Node.js example
const apiKey = process.env.CSAI_API_KEY;
```

### Preventing Key Exposure

**gitignore Entry:**
```
# Environment files
.env
.env.local
.env.production

# API key files
**/api-keys.txt
**/secrets.json
```

**GitHub Secret Scanning:**
If you accidentally commit an API key, GitHub may detect it and notify you. We'll also automatically revoke any exposed keys detected on public repositories.

## Making Authenticated Requests

### JavaScript/TypeScript

```typescript
const API_KEY = process.env.CSAI_API_KEY;
const API_URL = 'https://api.platform.example.com/v1';

async function sendChatMessage(sessionId: string, message: string) {
  const response = await fetch(`${API_URL}/chat`, {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${API_KEY}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      session_id: sessionId,
      message: message,
    }),
  });

  if (!response.ok) {
    throw new Error(`API Error: ${response.status}`);
  }

  return response.json();
}
```

### Python

```python
import os
import requests

API_KEY = os.getenv('CSAI_API_KEY')
API_URL = 'https://api.platform.example.com/v1'

def send_chat_message(session_id: str, message: str):
    headers = {
        'Authorization': f'Bearer {API_KEY}',
        'Content-Type': 'application/json',
    }
    
    payload = {
        'session_id': session_id,
        'message': message,
    }
    
    response = requests.post(
        f'{API_URL}/chat',
        headers=headers,
        json=payload,
    )
    
    response.raise_for_status()
    return response.json()
```

### cURL

```bash
API_KEY="sk_live_abc123def456"
SESSION_ID="sess_12345"

curl -X POST https://api.platform.example.com/v1/chat \
  -H "Authorization: Bearer $API_KEY" \
  -H "Content-Type: application/json" \
  -d "{
    \"session_id\": \"$SESSION_ID\",
    \"message\": \"What are your hours?\"
  }"
```

## Authentication Errors

### 401 Unauthorized

**Error Response:**
```json
{
  "error": {
    "code": "invalid_api_key",
    "message": "Invalid API key provided",
    "type": "authentication_error"
  }
}
```

**Common Causes:**
- API key is invalid or revoked
- Missing "Bearer" prefix in Authorization header
- Extra whitespace in API key
- Using test key with production endpoint

**Resolution:**
- Verify API key is correct
- Check Authorization header format
- Ensure key hasn't been revoked
- Confirm using correct environment (test vs. live)

### 403 Forbidden

**Error Response:**
```json
{
  "error": {
    "code": "insufficient_permissions",
    "message": "API key does not have permission for this operation",
    "type": "authorization_error"
  }
}
```

**Common Causes:**
- Read-only key attempting write operation
- Missing required permission
- Plan restrictions (feature not available in your tier)

**Resolution:**
- Use API key with appropriate permissions
- Upgrade plan if feature not available
- Contact support if permissions appear incorrect

### 429 Too Many Requests

**Error Response:**
```json
{
  "error": {
    "code": "rate_limit_exceeded",
    "message": "Too many requests. Please retry after 60 seconds.",
    "type": "rate_limit_error"
  },
  "retry_after": 60
}
```

**Common Causes:**
- Exceeded rate limit for your plan
- Burst of requests in short time
- Inefficient polling implementation

**Resolution:**
- Implement exponential backoff
- Check rate limits in response headers
- Upgrade plan for higher limits
- Use webhooks instead of polling

## Rate Limiting

### Rate Limit Headers

**Every API response includes:**
```
X-RateLimit-Limit: 50
X-RateLimit-Remaining: 47
X-RateLimit-Reset: 1698789600
```

- **X-RateLimit-Limit:** Max requests per minute
- **X-RateLimit-Remaining:** Requests left in current window
- **X-RateLimit-Reset:** Unix timestamp when limit resets

### Rate Limits by Plan

**Starter Plan:**
- 10 requests per second
- 100 requests per minute
- 10,000 requests per day

**Professional Plan:**
- 50 requests per second
- 500 requests per minute
- 100,000 requests per day

**Enterprise Plan:**
- Custom limits (typically 200+ req/sec)
- Negotiated based on needs
- Burst capacity available

### Handling Rate Limits

**Implementation Example:**
```python
import time
import requests

def make_request_with_retry(url, headers, payload, max_retries=3):
    for attempt in range(max_retries):
        response = requests.post(url, headers=headers, json=payload)
        
        if response.status_code == 429:
            retry_after = int(response.headers.get('Retry-After', 60))
            print(f"Rate limited. Retrying after {retry_after} seconds...")
            time.sleep(retry_after)
            continue
        
        return response
    
    raise Exception("Max retries exceeded")
```

## API Key Monitoring

### Usage Dashboard

**View API Key Activity:**
Settings > API Keys > [Key Name] > Usage

**Metrics Shown:**
- Total requests (24 hours, 7 days, 30 days)
- Success rate percentage
- Average response time
- Error breakdown by type
- Geographic distribution of requests
- Endpoint usage breakdown

### Usage Alerts

**Configure Alerts:**
Settings > API Keys > [Key Name] > Alerts

**Alert Types:**
- **High Volume:** Alert if requests exceed threshold
- **Error Rate:** Alert if error rate >5%
- **Unusual Activity:** ML-based anomaly detection
- **Geographic:** Requests from unexpected locations
- **New IP Address:** First-time IP addresses

**Notification Channels:**
- Email
- Slack
- Webhook
- SMS (Enterprise only)

### Audit Logs

**View API Activity:**
Settings > Security > Audit Logs

**Logged Events:**
- API key created
- API key revoked
- Failed authentication attempts
- Permission changes
- Unusual usage patterns

**Log Retention:**
- Starter: 30 days
- Professional: 90 days
- Enterprise: 1+ years (configurable)

## Testing API Keys

### Test Mode

**Using Test Keys:**
```bash
# Test key (sk_test_...)
curl -X POST https://api.platform.example.com/v1/chat \
  -H "Authorization: Bearer sk_test_xyz789" \
  -H "Content-Type: application/json" \
  -d '{"message": "Test message"}'
```

**Test Environment Characteristics:**
- Separate data from production
- No charges for API usage
- Lower rate limits
- Mock responses available
- Can reset test data anytime

### API Testing Tools

**Recommended Tools:**
- **Postman:** Save collections with test keys
- **Insomnia:** Environment variables for key management
- **curl:** Scripts with environment-based keys
- **Our API Explorer:** Built-in dashboard tool

**Dashboard API Explorer:**
Settings > API Keys > Test API
- Interactive request builder
- Automatic authentication
- Response viewer
- Code generation (curl, Python, JS)

## Advanced Authentication

### API Key Scopes (Enterprise Only)

**Fine-Grained Permissions:**
- `chat:read` - Read chat messages
- `chat:write` - Send chat messages
- `sessions:read` - View session data
- `sessions:write` - Create/modify sessions
- `knowledge:read` - Access knowledge base
- `knowledge:write` - Modify knowledge base
- `analytics:read` - View analytics
- `admin:*` - Full administrative access

**Example Scope Assignment:**
```
Key Name: Mobile App
Scopes: chat:write, sessions:read, sessions:write
(Cannot access knowledge base or analytics)
```

### IP Whitelisting (Enterprise Only)

**Restrict API key to specific IPs:**
Settings > API Keys > [Key Name] > IP Whitelist

**Add IP Ranges:**
```
192.168.1.100      # Single IP
192.168.1.0/24     # CIDR range
203.0.113.0/24     # Another range
```

**Benefits:**
- Additional security layer
- Prevent key usage if stolen
- Useful for server-to-server communication

### Webhook Signatures

**For incoming webhooks, we sign requests:**

**Header:**
```
X-CSAI-Signature: sha256=abc123...
```

**Verify Signature (Python):**
```python
import hmac
import hashlib

def verify_webhook(payload, signature, secret):
    computed = hmac.new(
        secret.encode(),
        payload.encode(),
        hashlib.sha256
    ).hexdigest()
    
    expected = f"sha256={computed}"
    return hmac.compare_digest(expected, signature)
```

## Migration Guide

### Migrating from Basic Auth

**Old Method (Deprecated):**
```
Authorization: Basic base64(username:password)
```

**New Method:**
```
Authorization: Bearer sk_live_abc123def456
```

**Migration Steps:**
1. Create new API key in dashboard
2. Update application code to use Bearer token
3. Deploy and test
4. Basic auth will be disabled on [date]

### Migrating Between Environments

**Development → Staging:**
1. Use test API keys throughout development
2. Create separate staging API keys
3. Update staging environment variables
4. Test full integration in staging

**Staging → Production:**
1. Create production API keys (sk_live_...)
2. Update production environment variables
3. Deploy with new keys
4. Monitor for 24 hours
5. Revoke staging keys if used for production testing

## Troubleshooting

### Common Issues

**Issue: "API key not found"**
- Verify key hasn't been revoked
- Check for extra whitespace
- Ensure correct environment (test vs. live)

**Issue: Intermittent 401 errors**
- Check if key is being rotated elsewhere
- Verify no rate limiting (429 should appear instead)
- Confirm application isn't mixing keys

**Issue: Requests work in Postman but not in code**
- Compare headers exactly
- Check for encoding issues
- Verify Bearer prefix included
- Ensure Content-Type header set

**Issue: High latency on authenticated requests**
- Not typically authentication-related
- Check API status page
- Review rate limiting headers
- Contact support if persistent

### Getting Help

**Documentation:**
- Full API Reference: api.platform.example.com/docs
- Interactive API Explorer: Dashboard > API Keys > Test API

**Support:**
- Email: api-support@example.com
- Developer Forum: community.platform.example.com
- Live Chat: Available for Professional and Enterprise

**Include in Support Request:**
- API key prefix (e.g., sk_live_abc1...)
- Request timestamp
- Full error response
- Code snippet (with key redacted)
- Environment (test/live)

## Security Incident Response

### If API Key Compromised

**Immediate Actions:**
1. Revoke compromised key immediately
2. Create new API key with different name
3. Review audit logs for unauthorized usage
4. Check for unusual activity in dashboard
5. Update applications with new key

**Contact Security Team:**
security@example.com or call emergency hotline (Enterprise customers)

**We Will:**
- Investigate scope of compromise
- Review access logs
- Determine if data accessed
- Provide incident report
- Recommend additional security measures

**Prevention:**
- Enable alerts for unusual activity
- Rotate keys regularly
- Use secret management tools
- Implement IP whitelisting (Enterprise)
- Regular security audits

## API Key FAQ

**Q: How many API keys can I create?**
- Starter: Up to 5 keys
- Professional: Up to 25 keys
- Enterprise: Unlimited

**Q: Can I use the same key across multiple applications?**
Yes, but not recommended. Use separate keys to:
- Track usage per application
- Revoke access to one app without affecting others
- Set different permissions per application

**Q: Do API keys expire?**
No automatic expiration, but we recommend rotating every 90 days for security.

**Q: Can I recover a deleted API key?**
No. Once deleted/revoked, you must create a new key.

**Q: What happens to API keys if I downgrade my plan?**
Keys remain active but subject to new plan's rate limits and feature restrictions.

**Q: Can I transfer API keys to another account?**
No. API keys are tied to specific accounts and cannot be transferred.

**Q: How long after creation can I view the full API key?**
Only during initial creation. After closing the modal, only the prefix is shown.

## Additional Resources

**API Documentation:**
https://api.platform.example.com/docs

**Code Examples:**
https://github.com/example/csai-examples

**Developer Community:**
https://community.platform.example.com

**Status Page:**
https://status.platform.example.com

**Security:**
security@example.com

