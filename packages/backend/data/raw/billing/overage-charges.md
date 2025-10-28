# Usage Overage Charges - Complete Guide

## What Are Overage Charges?

Overage charges are additional fees that apply when you exceed the limits included in your subscription plan. These charges ensure you can continue using the service without interruption while paying only for what you actually use.

## Query Overage Rates

### Per-Query Pricing

**Starter Plan (500 queries/month included):**
- Overage Rate: **$0.15 per additional query**
- Example: 750 queries used = 250 overage × $0.15 = $37.50 overage charge

**Professional Plan (5,000 queries/month included):**
- Overage Rate: **$0.10 per additional query**
- Example: 5,300 queries used = 300 overage × $0.10 = $30.00 overage charge

**Enterprise Plan:**
- **Unlimited queries** - No overage charges ever

### How Queries Are Counted

**What Counts as One Query:**
- Each message sent by end-user to the AI assistant
- Includes both simple and complex questions
- Multi-turn conversations: Each user message = 1 query
- Retry or regenerate requests: Count as separate queries

**What Doesn't Count:**
- AI responses to user queries (only user inputs count)
- Internal system operations (routing decisions, caching)
- Failed queries that returned errors
- Test queries from your team during setup (first 50 queries free)

**Example Conversation:**
```
User: "What's my account balance?" → 1 query
AI: "Your balance is $42.50"
User: "When is my next bill due?" → 1 query (Total: 2)
AI: "Your next bill is due on Nov 15"
User: "Can I change my payment method?" → 1 query (Total: 3)
AI: "Yes, go to Settings > Payment Methods"
```
Total Queries: 3

## API Call Overage

### API Request Limits

**Starter Plan:**
- Included: 1,000 API requests/month
- Overage Rate: **$0.05 per additional request**

**Professional Plan:**
- Included: 10,000 API requests/month
- Overage Rate: **$0.01 per additional request**

**Enterprise Plan:**
- Unlimited API requests

### What Counts as an API Request

**Counted Requests:**
- POST /api/v1/chat (send message)
- GET /api/v1/sessions/:id (load conversation)
- POST /api/v1/sessions (create session)
- GET /api/v1/analytics (retrieve analytics data)
- All authenticated API endpoint calls

**Not Counted:**
- GET /health (health check)
- OPTIONS requests (CORS preflight)
- Failed authentication attempts
- Requests that return 5xx errors (our fault)
- Webhook deliveries (outbound)

### Rate Limiting

**Starter Plan:**
- 10 requests per second
- 100 requests per minute

**Professional Plan:**
- 50 requests per second
- 500 requests per minute

**Enterprise Plan:**
- Custom limits negotiated in contract
- Typically 200+ requests per second

When rate limit exceeded, you'll receive HTTP 429 (Too Many Requests) with Retry-After header.

## Storage Overage

### Knowledge Base Document Limits

**Starter Plan:**
- Included: 100 documents
- Overage: Cannot exceed limit (must upgrade or remove documents)

**Professional Plan:**
- Included: 1,000 documents
- Overage: $0.50 per 100 additional documents per month

**Enterprise Plan:**
- Unlimited documents

### Document Size Limits

**Per Document:**
- Maximum file size: 10 MB
- Supported formats: PDF, TXT, MD, DOCX, HTML
- Large documents automatically chunked for processing

**Total Storage:**
- Starter: 1 GB total
- Professional: 10 GB total
- Enterprise: Unlimited (within reason)

### What Counts as a Document

- Each file uploaded to knowledge base = 1 document
- Version updates don't create new documents (replace existing)
- Deleted documents stop counting immediately
- Archived documents still count toward limit

## Agent Seat Overage

### Additional Seats

**Starter Plan:**
- Included: 2 agent seats
- Additional: **$25 per seat per month**

**Professional Plan:**
- Included: 5 agent seats
- Additional: **$25 per seat per month**

**Enterprise Plan:**
- Unlimited seats included

### How Seats Are Billed

**Prorated Charges:**
Adding seat on day 15 of 30-day cycle:
- Daily rate: $25 / 30 = $0.83/day
- Days remaining: 15 days
- Charge: 15 × $0.83 = $12.50

**Full Billing Cycle:**
On next renewal, full $25/month charged for additional seat.

**Removing Seats:**
- Prorated credit on next invoice
- Removed immediately (user loses access)
- Can re-add seats anytime

## History Retention Overage

### Standard Retention Periods

**Starter Plan:** 30 days (cannot be extended)

**Professional Plan:**
- Standard: 90 days
- Extended (add-on): 1 year for **$50/month**

**Enterprise Plan:**
- Unlimited retention (forever)

### What Happens to Old Conversations

**After Retention Period:**
- Conversations automatically archived
- No longer searchable in dashboard
- Can still export within 30 days of archiving
- Permanently deleted after archive period

**Export Before Deletion:**
- Settings > Data Export > Conversation History
- Download as JSON or CSV
- Includes all messages, timestamps, metadata

## Monitoring Your Usage

### Real-Time Usage Dashboard

**Access:** Settings > Usage

**Displays:**
- Current month usage vs. plan limits
- Projected overage charges based on current pace
- Daily usage breakdown
- Overage cost estimate

**Visual Indicators:**
- **Green:** <80% of limit used
- **Yellow:** 80-100% of limit used
- **Red:** Over limit (overages accruing)

### Usage Alerts

**Automatic Email Alerts:**
Set thresholds in Settings > Usage Alerts:

**Default Alerts:**
- 50% of limit used
- 80% of limit used
- 100% of limit used (exceeded)
- Daily digest if in overage

**Custom Alerts:**
- Set any percentage threshold (e.g., 75%, 90%)
- Set absolute usage (e.g., alert at 4,500 queries)
- Alert via email, Slack, or webhook

### Usage API

**Monitor programmatically:**
```
GET /api/v1/usage/current
Response:
{
  "period": "2025-10",
  "queries": {
    "used": 5243,
    "limit": 5000,
    "overage": 243,
    "cost": 24.30
  },
  "api_calls": {
    "used": 8900,
    "limit": 10000,
    "overage": 0,
    "cost": 0
  },
  "estimated_total_overage": 24.30
}
```

Use this to implement client-side usage warnings or automatic scaling logic.

## Managing and Reducing Overages

### Short-Term Solutions

**1. Optimize Query Usage**
- Implement client-side caching for common questions
- Batch similar queries when possible
- Use streaming responses to reduce redundant requests

**2. Implement Rate Limiting**
- Limit queries per user per hour
- Add cooldown periods between queries
- Queue queries during peak usage

**3. Filter Low-Value Queries**
- Block spam or test queries
- Implement query validation before sending
- Educate users on effective query patterns

### Long-Term Solutions

**1. Upgrade Your Plan**
If you consistently exceed limits, upgrading is usually more cost-effective than paying overages:

**Example Analysis:**
Current: Starter plan ($49/month) + 1,500 avg overage queries
- Starter base: $49
- Overage (1,500 × $0.15): $225
- Total: $274/month

vs. Professional plan ($199/month):
- Includes 5,000 queries (no overage)
- Saves $75/month

**Break-Even Point:**
- Starter: Upgrade to Professional if using >1,500 queries/month
- Professional: Upgrade to Enterprise if using >8,000 queries/month

**2. Optimize Knowledge Base**
- Remove duplicate or outdated documents
- Consolidate related documents
- Archive seasonal content when not in use

**3. Implement Smart Routing**
- Pre-filter queries by complexity
- Use cheaper AI models for simple queries
- Cache frequent responses

## Billing for Overages

### When Overages Appear on Invoices

**Timing:**
- Usage measured: Oct 1-31
- Appears on invoice: Nov 1
- Charged: Nov invoice due date (typically Nov 7)

**One Month Delay:**
You always see previous month's overages on current month's invoice.

### Overage Invoice Line Items

**Example Invoice Section:**
```
Subscription Charges
  Professional Plan - Monthly         $199.00

Usage Charges (Oct 2025)
  Query Overage (243 queries)          $24.30
  API Call Overage (0 calls)            $0.00
  Additional Agent Seats (2)           $50.00
  
Subtotal                              $273.30
```

### Disputing Overage Charges

**If You Believe Overage is Incorrect:**

1. Review usage logs in Settings > Usage History
2. Export detailed usage report
3. Identify discrepancies
4. Contact billing@example.com with:
   - Invoice number
   - Specific overage in question
   - Usage logs showing different numbers
   - Explanation of discrepancy

**Investigation Process:**
- Billing team reviews within 3 business days
- System logs checked against your account
- If error found: Credit issued on next invoice
- If usage correct: Detailed breakdown provided

**Common Resolution:**
95% of disputed overages are due to:
- Misunderstanding what counts as a query
- Test traffic not excluded (must use test mode)
- Multiple team members using service
- Third-party integrations making API calls

## Usage Optimization Best Practices

### For High Query Volume

**1. Implement Smart Caching**
```
Cache common queries:
- "What are your hours?" → Cache 24 hours
- "What's your return policy?" → Cache 1 week
- Account-specific queries → Don't cache
```

**2. Use Pagination**
Instead of retrieving full conversation history, paginate:
- First load: Last 20 messages
- User scrolls up: Load next 20
- Reduces API calls by 70-80%

**3. Batch Operations**
Group related operations:
- Bulk document uploads (1 API call vs N calls)
- Batch analytics requests
- Aggregate session data

### For High API Usage

**1. Webhook Instead of Polling**
Don't poll for updates:
- ❌ Check status every 10 seconds → 8,640 API calls/day
- ✓ Use webhooks for status updates → 0 API calls

**2. Efficient Session Management**
- Store session data locally (browser localStorage)
- Only sync on significant events (new session, explicit save)
- Avoid loading full history on every page load

**3. Use Query Parameters**
Reduce response size with field selection:
```
GET /api/v1/sessions?fields=id,created_at,message_count
vs
GET /api/v1/sessions (returns full sessions with all messages)
```

### For Document Management

**1. Document Versioning**
- Update documents in-place (don't create duplicates)
- Delete old versions explicitly
- Use version control outside the platform

**2. Consolidate Documents**
- Combine related FAQs into single document
- Merge policy updates into master policy document
- Reduces total document count

**3. Archive Seasonal Content**
- Holiday policies: Archive off-season
- Seasonal products: Upload when relevant
- Quarterly updates: Remove outdated quarters

## Overage Caps and Limits

### Maximum Overage Protection

**To prevent unexpectedly large bills:**

**Starter Plan:**
- Overage cap: $100/month (667 additional queries)
- After cap: Service paused, upgrade required

**Professional Plan:**
- Overage cap: $500/month (5,000 additional queries)
- After cap: Service paused, upgrade required

**Setting Your Own Cap:**
1. Go to Settings > Usage > Overage Protection
2. Set maximum overage amount (e.g., $50)
3. Choose behavior when reached:
   - Pause service until next cycle
   - Send alert and continue (no cap)
   - Require manual approval to continue

### What Happens at Overage Cap

**When Limit Reached:**
1. Service automatically pauses
2. Immediate email and dashboard notification
3. Users see: "Usage limit reached. Contact admin to continue."
4. Read-only access maintained (view history, export data)

**Resume Service:**
- Remove overage cap (Settings > Usage)
- Upgrade to higher plan
- Wait until next billing cycle

**Emergency Override:**
Enterprise customers can contact account manager for temporary cap lift.

## FAQ About Overages

**Q: Can I prepay for overages?**
No. Overages are calculated at month end and billed in arrears. However, you can upgrade to a plan with higher limits for predictable costs.

**Q: Do unused queries roll over to next month?**
No. Query limits reset on the first day of each billing cycle. Unused queries do not accumulate.

**Q: What if I only exceed my limit one time?**
You'll be charged overage for that month. If it's unusual usage, consider it a one-time cost. If it becomes consistent, upgrade your plan.

**Q: Can I get a refund if I didn't realize I was accruing overages?**
First-time courtesy: We may waive or reduce overage charges once if you:
- Enable usage alerts for the future
- Were not receiving alert emails (verify settings)
- Contact us within 15 days of invoice

**Q: How can I forecast my monthly costs?**
Use the usage projection in Settings > Usage. It estimates end-of-month totals based on current pace, including projected overage costs.

**Q: Are there any hidden fees beyond overages?**
No. All fees are documented:
- Base subscription
- Usage overages (queries, API, storage)
- Additional seats ($25/seat)
- Add-ons (extended retention $50)
- Taxes (varies by location)
- Late fees (if payment past due)

**Q: What's the most cost-effective way to handle high usage?**
Upgrade to the next plan tier. Enterprise customers with unlimited usage never worry about overages. Calculate your break-even point and upgrade before consistently hitting overages.

## Need Help?

**Usage Analysis:**
Not sure why usage is high? Request free usage analysis:
- Email: usage@example.com
- Include: Account number, time period of concern
- We'll review and provide optimization recommendations
- Available to Professional and Enterprise customers

**Billing Questions:**
- Email: billing@example.com
- Phone: 1-800-555-CSAI

**Upgrade to Reduce Overages:**
- Compare plans: platform.example.com/pricing
- Instant upgrade: Settings > Subscription > Upgrade
- Questions: sales@example.com

