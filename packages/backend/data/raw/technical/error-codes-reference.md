# API Error Codes Reference

## Error Response Format

All API errors follow this structure:

```json
{
  "error": {
    "code": "invalid_request",
    "message": "Human-readable error description",
    "type": "request_error",
    "param": "message",
    "request_id": "req_abc123"
  }
}
```

## Error Types

### `authentication_error`
Authentication failed or invalid credentials.

**HTTP Status:** 401 Unauthorized

### `authorization_error`
Authenticated but lacking permission.

**HTTP Status:** 403 Forbidden

### `request_error`
Invalid request parameters or format.

**HTTP Status:** 400 Bad Request

### `rate_limit_error`
Too many requests.

**HTTP Status:** 429 Too Many Requests

### `server_error`
Something went wrong on our end.

**HTTP Status:** 500-599

## Common Error Codes

### Authentication Errors (401)

**`invalid_api_key`**
```json
{
  "code": "invalid_api_key",
  "message": "Invalid API key provided",
  "type": "authentication_error"
}
```
**Resolution:** Check your API key for typos or verify it hasn't been revoked.

**`missing_api_key`**
```json
{
  "code": "missing_api_key",
  "message": "No API key provided in Authorization header",
  "type": "authentication_error"
}
```
**Resolution:** Include `Authorization: Bearer YOUR_API_KEY` header.

**`expired_api_key`**
```json
{
  "code": "expired_api_key",
  "message": "API key has expired",
  "type": "authentication_error"
}
```
**Resolution:** Generate a new API key from dashboard.

### Authorization Errors (403)

**`insufficient_permissions`**
```json
{
  "code": "insufficient_permissions",
  "message": "API key does not have permission for this operation",
  "type": "authorization_error"
}
```
**Resolution:** Use API key with appropriate permissions or upgrade plan.

**`feature_not_available`**
```json
{
  "code": "feature_not_available",
  "message": "This feature is not available on your plan",
  "type": "authorization_error"
}
```
**Resolution:** Upgrade to Professional or Enterprise plan.

### Request Errors (400)

**`invalid_request`**
```json
{
  "code": "invalid_request",
  "message": "Request body is not valid JSON",
  "type": "request_error"
}
```
**Resolution:** Ensure request body is valid JSON.

**`missing_required_param`**
```json
{
  "code": "missing_required_param",
  "message": "Missing required parameter: message",
  "type": "request_error",
  "param": "message"
}
```
**Resolution:** Include the specified required parameter.

**`invalid_param_value`**
```json
{
  "code": "invalid_param_value",
  "message": "Parameter 'message' must be non-empty string",
  "type": "request_error",
  "param": "message"
}
```
**Resolution:** Provide valid value for the parameter.

**`message_too_long`**
```json
{
  "code": "message_too_long",
  "message": "Message exceeds maximum length of 2000 characters",
  "type": "request_error",
  "param": "message"
}
```
**Resolution:** Shorten your message to 2000 characters or less.

**`session_not_found`**
```json
{
  "code": "session_not_found",
  "message": "Session 'sess_abc123' does not exist",
  "type": "request_error",
  "param": "session_id"
}
```
**Resolution:** Use valid session_id or create new session.

**`invalid_session_id`**
```json
{
  "code": "invalid_session_id",
  "message": "Session ID format is invalid",
  "type": "request_error",
  "param": "session_id"
}
```
**Resolution:** Session IDs must match format `sess_[a-zA-Z0-9]+`

### Rate Limit Errors (429)

**`rate_limit_exceeded`**
```json
{
  "code": "rate_limit_exceeded",
  "message": "Rate limit exceeded. Retry after 60 seconds",
  "type": "rate_limit_error"
}
```
**Response Headers:**
```
X-RateLimit-Limit: 50
X-RateLimit-Remaining: 0
X-RateLimit-Reset: 1698789600
Retry-After: 60
```
**Resolution:** Wait for rate limit reset or implement exponential backoff.

**`quota_exceeded`**
```json
{
  "code": "quota_exceeded",
  "message": "Monthly query quota exceeded. Upgrade plan or wait for reset",
  "type": "rate_limit_error"
}
```
**Resolution:** Upgrade plan or wait for monthly quota reset.

### Server Errors (500-599)

**`internal_error`**
```json
{
  "code": "internal_error",
  "message": "An internal server error occurred",
  "type": "server_error",
  "request_id": "req_abc123"
}
```
**Resolution:** Retry request. If persists, contact support with request_id.

**`ai_service_unavailable`**
```json
{
  "code": "ai_service_unavailable",
  "message": "AI service temporarily unavailable",
  "type": "server_error"
}
```
**Resolution:** Retry after brief delay. Check status page.

**`timeout_error`**
```json
{
  "code": "timeout_error",
  "message": "Request timed out after 30 seconds",
  "type": "server_error"
}
```
**Resolution:** Retry with simpler query or contact support.

## Error Handling Best Practices

### Retry Logic

```python
import time
import requests

def make_request_with_retry(url, max_retries=3):
    for attempt in range(max_retries):
        try:
            response = requests.post(url, json=data, timeout=30)
            
            if response.status_code == 429:
                # Rate limited - use Retry-After header
                retry_after = int(response.headers.get('Retry-After', 60))
                time.sleep(retry_after)
                continue
            
            if response.status_code >= 500:
                # Server error - exponential backoff
                wait_time = (2 ** attempt) * 1
                time.sleep(wait_time)
                continue
            
            response.raise_for_status()
            return response.json()
            
        except requests.Timeout:
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
            else:
                raise
    
    raise Exception("Max retries exceeded")
```

### Logging Errors

```javascript
async function apiCall(endpoint, data) {
  try {
    const response = await fetch(endpoint, {
      method: 'POST',
      headers: { 'Authorization': `Bearer ${API_KEY}` },
      body: JSON.stringify(data),
    });
    
    if (!response.ok) {
      const error = await response.json();
      console.error('API Error:', {
        code: error.error.code,
        message: error.error.message,
        requestId: error.error.request_id,
        endpoint,
        statusCode: response.status,
      });
      throw new APIError(error);
    }
    
    return await response.json();
  } catch (error) {
    // Log and re-throw
    console.error('Request failed:', error);
    throw error;
  }
}
```

### User-Friendly Messages

```javascript
function getUserFriendlyError(error) {
  const errorMap = {
    'rate_limit_exceeded': 'Too many requests. Please try again in a moment.',
    'invalid_api_key': 'Authentication failed. Please check your credentials.',
    'message_too_long': 'Your message is too long. Please shorten it to 2000 characters.',
    'quota_exceeded': 'Monthly usage limit reached. Please upgrade your plan.',
    'ai_service_unavailable': 'Service temporarily unavailable. Please try again shortly.',
    'internal_error': 'Something went wrong. Please try again.',
  };
  
  return errorMap[error.code] || 'An unexpected error occurred. Please contact support.';
}
```

## Webhook Error Codes

Webhook-specific error codes:

**`webhook_delivery_failed`**
Webhook delivery failed after all retries.

**`invalid_signature`**
Webhook signature verification failed.

**`webhook_timeout`**
Webhook endpoint didn't respond within 5 seconds.

## Status Codes Summary

| Code | Meaning | Action |
|------|---------|--------|
| 200 | Success | Request completed successfully |
| 400 | Bad Request | Fix request parameters |
| 401 | Unauthorized | Check API key |
| 403 | Forbidden | Check permissions or upgrade plan |
| 404 | Not Found | Verify resource exists |
| 429 | Rate Limited | Wait and retry |
| 500 | Server Error | Retry request |
| 503 | Service Unavailable | Check status page, retry later |

## Getting Help

If you encounter an error not listed here:

1. **Check request_id** in error response
2. **Review our status page:** https://status.platform.example.com
3. **Search documentation:** https://docs.platform.example.com
4. **Contact support:** support@example.com

Include in your support request:
- Error code
- Request ID
- Timestamp
- What you were trying to do
- Code snippet (with API key redacted)

## Additional Resources

**API Documentation:** https://api.platform.example.com/docs
**Status Page:** https://status.platform.example.com
**Developer Forum:** https://community.platform.example.com

