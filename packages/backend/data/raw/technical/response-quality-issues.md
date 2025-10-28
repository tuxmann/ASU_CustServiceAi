# Response Quality Issues - Troubleshooting

## Overview

If the AI assistant is giving incorrect, irrelevant, or low-quality responses, this guide will help you diagnose and fix the issue.

## Common Issues

### 1. Generic or Unhelpful Responses

**Symptom:**
AI gives vague answers like "I don't have enough information" or "Please contact support" instead of useful responses.

**Possible Causes:**
- Knowledge base documents missing or outdated
- Query not matching existing content semantically
- Retrieval settings too restrictive

**Solutions:**

**Check Knowledge Base:**
1. Go to Knowledge Base > Documents
2. Search for content related to user's query
3. If missing, upload relevant documents

**Optimize Documents:**
- Add FAQ sections to documents
- Use clear headings and structure
- Include common question variations

**Test Retrieval:**
Dashboard > Knowledge Base > Test Search
- Enter user's question
- See which documents matched
- If no good matches, improve document content

### 2. Incorrect or Outdated Information

**Symptom:**
AI provides factually wrong information or references old policies/prices.

**Causes:**
- Outdated documents in knowledge base
- Conflicting information across documents
- Document not updated after policy change

**Solutions:**

**Audit Knowledge Base:**
Review documents for accuracy:
- Check pricing documents match current plans
- Verify policies are current
- Remove deprecated content

**Update Documents:**
1. Knowledge Base > Documents
2. Find outdated document
3. Click "Replace" and upload new version
4. Old version archived automatically

**Version Documents:**
Include effective dates in documents:
```markdown
# Pricing Plans
Last Updated: October 28, 2025
Effective: November 1, 2025
```

### 3. Wrong Agent Responding

**Symptom:**
Technical Agent answers billing questions, or Policy Agent handles technical issues.

**Cause:**
Routing classifier misidentifies query intent.

**Solutions:**

**Review Routing Analytics:**
Dashboard > Analytics > Routing

See routing accuracy and common misclassifications.

**Improve Query Classification:**
- Add routing keywords to documents
- Ensure documents properly categorized (Billing/Technical/Policy)
- Enterprise: Request custom routing rules

**Example:**
If "How much does it cost?" goes to Technical instead of Billing, ensure billing documents include phrases like "pricing," "cost," "payment," etc.

### 4. Response Cuts Off Mid-Sentence

**Symptom:**
Response stops abruptly before complete.

**Causes:**
- Token limit reached
- Streaming connection dropped
- Timeout occurred

**Solutions:**

**Check Token Limits:**
Max response length: 500 tokens (~375 words)

If query needs longer response:
- Break into multiple questions
- Request summary first, then details

**Verify Streaming:**
- Check browser console for errors
- Test connection stability
- See [Streaming Troubleshooting Guide](streaming-responses-not-working.md)

### 5. Response Not Relevant to Question

**Symptom:**
AI seems to answer a different question than asked.

**Causes:**
- Query ambiguous or unclear
- Retrieved wrong documents
- Context from previous messages misleading

**Solutions:**

**Ask More Specific Questions:**

❌ Bad: "Tell me about plans"
✓ Good: "What are your pricing plans and what's included in each?"

❌ Bad: "How do I change it?"
✓ Good: "How do I change my subscription plan from Starter to Professional?"

**Start New Conversation:**
If context from earlier messages is confusing the AI:
- Click "New Chat" button
- Ask question in fresh session

**Provide Context:**
"I'm on the Starter plan and want to know how to add more agent seats."

### 6. Response Too Technical or Too Simple

**Symptom:**
Answer doesn't match user's technical level.

**Solution:**
Specify desired detail level in question:

"Explain API authentication for beginners"
vs.
"What are the technical details of HMAC signature verification for webhooks?"

### 7. Can't Find Recent Information

**Symptom:**
AI says "I don't have information about that" for recently added features.

**Cause:**
New documents still processing or not yet indexed.

**Solution:**

**Check Document Status:**
Knowledge Base > Documents > Status column

Wait for "Processing" → "Ready" (usually 30-60 seconds)

**Force Re-indexing (Enterprise):**
Contact support to trigger immediate re-indexing.

## Improving Response Quality

### Tips for Better Questions

**Be Specific:**
❌ "How does billing work?"
✓ "How am I charged for API usage over my monthly limit?"

**Include Context:**
❌ "Can I cancel?"
✓ "I'm on annual Professional plan. Can I cancel mid-year and get refund?"

**One Topic Per Question:**
❌ "What are your pricing plans, payment methods, refund policy, and how do I upgrade?"
✓ Ask each as separate question

### Improving Knowledge Base

**Add FAQ Sections:**
```markdown
## Frequently Asked Questions

### How do I cancel my subscription?

To cancel your subscription:
1. Log into your account
2. Go to Settings > Subscription
3. Click "Cancel Subscription"
...
```

**Use Question Headings:**
```markdown
### What payment methods do you accept?
### How do I update my credit card?
### When will I be charged?
```

**Include Keywords:**
Add variations of how users might ask:
- "cancel subscription"
- "cancel account"
- "terminate service"
- "stop billing"
- "close account"

**Cross-Reference:**
Link related topics:
"See also: [Refund Policy](#refund-policy)"

## Testing and Validation

### Test Common Questions

**Dashboard:** Settings > Testing > Sample Questions

Enter common questions and verify responses:
- ✓ Accurate information
- ✓ Relevant to question
- ✓ Complete answer
- ✓ Appropriate level of detail

**If response poor:**
1. Identify what's missing
2. Update knowledge base
3. Re-test

### User Feedback

**Enable Feedback Collection:**
Settings > Chat Interface > Enable Thumbs Up/Down

Track response quality metrics:
- Dashboard > Analytics > Response Quality
- See which questions get positive/negative feedback
- Investigate negative feedback patterns

**Act on Feedback:**
- Review questions with 👎 reactions
- Identify gaps in knowledge base
- Add or improve documents

### A/B Testing (Enterprise)

Test document variations:
1. Create two versions of a document
2. Route 50% of traffic to each
3. Compare response quality metrics
4. Keep better-performing version

## Response Quality Metrics

### Dashboard Metrics

**Analytics > Response Quality:**

**Metrics Shown:**
- Average response rating (👍/👎)
- Response relevance score (internal metric)
- Documents retrieved per query
- Average response time
- Routing accuracy

**Filters:**
- By date range
- By agent type (Billing/Technical/Policy)
- By user segment

### Setting Quality Baselines

**Recommended Targets:**
- 👍 rating: >80%
- Response time: <2 seconds
- Routing accuracy: >90%
- Document retrieval: 3-5 relevant docs per query

## When to Contact Support

**Contact support if:**
- Response quality suddenly declined
- Specific questions consistently get poor responses despite good documents
- Routing accuracy is low (<80%)
- Responses contradict knowledge base content
- Enterprise customers: Request manual review of specific interactions

**Include in Support Request:**
1. Example questions with poor responses
2. Expected vs. actual responses
3. Relevant knowledge base documents
4. Session IDs for specific examples
5. Screenshots if helpful

**Support Channels:**
- Email: support@example.com
- Dashboard: Help > Contact Support
- Enterprise: Contact your account manager

## Advanced Optimization (Enterprise)

### Custom Retrieval Settings

Adjust how documents are retrieved:
- **Top K:** Number of document chunks to retrieve (default: 5)
- **Similarity Threshold:** Minimum relevance score (default: 0.7)
- **Reranking:** Enable ML reranking for better relevance

**Contact Enterprise support to adjust these settings.**

### Custom Routing Rules

Define explicit routing rules:
"If question contains 'invoice' OR 'payment' → Billing Agent"
"If question contains 'API' OR 'integration' → Technical Agent"

### Response Templates

Create templates for common questions:
```
Question: "What are your business hours?"
Response Template: "Our support hours are {hours} in {timezone}..."
```

Auto-filled from knowledge base.

## Monitoring and Alerts

### Set Up Alerts

**Dashboard:** Settings > Alerts > Response Quality

**Alert Conditions:**
- 👎 feedback rate exceeds 20%
- Average response time >5 seconds
- Routing accuracy drops below 85%
- Retrieval failure rate >10%

**Notification Methods:**
- Email
- Slack
- Webhook

### Regular Reviews

**Weekly:**
- Review response quality metrics
- Check user feedback
- Identify trends

**Monthly:**
- Audit knowledge base
- Update outdated documents
- Add new content for common questions

**Quarterly:**
- Comprehensive quality review
- Enterprise: Schedule with account manager

## Additional Resources

**Documentation:**
- Knowledge Base Best Practices: https://docs.platform.example.com/kb-best-practices
- Improving AI Responses: https://docs.platform.example.com/improve-responses

**Training:**
- Webinar: Optimizing Your Knowledge Base (monthly)
- Register: https://platform.example.com/webinars

**Community:**
- Forum: https://community.platform.example.com
- Share tips and get advice from other customers

**Support:**
- Email: support@example.com
- Enterprise: Contact your account manager

