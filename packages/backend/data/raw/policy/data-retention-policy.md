# Data Retention and Deletion Policy

**Last Updated:** October 28, 2025
**Effective Date:** November 1, 2025

## Overview

This Data Retention and Deletion Policy explains how long we keep your information and how we delete it when no longer needed.

**Purpose:** Balance operational needs, legal requirements, and your privacy rights.

## General Retention Principles

### 1. Necessity

We retain data only as long as necessary for:
- Providing the Service
- Meeting legal obligations
- Resolving disputes
- Enforcing agreements

### 2. Minimal Retention

We minimize retention periods while ensuring:
- Service functionality
- Security and fraud prevention
- Compliance with regulations

### 3. Secure Deletion

When retention period expires:
- Data securely deleted
- Backups overwritten
- No recovery possible

### 4. User Control

You can request deletion of your data subject to:
- Legal retention requirements
- Pending transactions
- Dispute resolution needs

## Retention Periods by Data Type

### Account Data

**Active Accounts:**
Retained while account is active.

**Canceled Accounts:**
- **Days 1-30:** Account accessible (read-only), data exportable
- **Days 31-90:** Account suspended, data archived and accessible via support request
- **After 90 days:** Permanent deletion

**Components:**
- Email address
- Account credentials (hashed)
- Profile information
- Subscription details

**Exceptions:**
- Financial records: 7 years (legal requirement)
- Support tickets: 3 years
- Security logs: 2 years

### Conversation Data

**Retention by Plan:**
- **Starter:** 30 days of conversation history
- **Professional:** 90 days of conversation history
- **Enterprise:** Unlimited (or custom period per agreement)

**After Retention Period:**
- Conversations automatically archived
- Accessible for 30 additional days
- Then permanently deleted

**Early Deletion:**
Users can delete conversations anytime:
- Dashboard > Conversations > Select > Delete
- API: DELETE /api/v1/sessions/{id}

**Enterprise Custom Retention:**
Enterprise customers can configure:
- Extended retention (1+ years)
- Immediate deletion
- Custom archival policies

### Knowledge Base Documents

**Active Documents:**
Retained while in your knowledge base.

**Deleted Documents:**
- **Soft delete:** 30-day recovery period
- **After 30 days:** Permanent deletion including embeddings

**Manual Deletion:**
- Dashboard > Knowledge Base > Select Document > Delete
- API: DELETE /api/v1/knowledge-base/documents/{id}

**Automatic Cleanup:**
Embeddings for deleted documents removed within 24 hours.

### API Logs

**Request/Response Logs:**
- **Metadata:** Retained for 90 days
- **Content:** Not logged (privacy)
- **Errors:** Full logs retained for 90 days (for debugging)

**Purpose:**
- Debugging and troubleshooting
- Usage analytics
- Security monitoring
- Billing verification

**Deletion:**
- Automatic after 90 days
- Cannot be recovered after deletion
- Available via export during retention period

### Analytics Data

**Aggregated Analytics:**
Retained indefinitely (anonymized, no personal identifiers).

**Individual Analytics:**
- **User-level:** 12 months
- **Session-level:** Per conversation retention
- **Account-level:** While account active + 1 year

**Data Included:**
- Usage patterns
- Feature adoption
- Performance metrics
- Response quality

**Anonymization:**
After 12 months, individual data aggregated and anonymized.

### Billing and Payment Data

**Invoices:**
- **Retention:** 7 years (legal requirement - tax/accounting)
- **Includes:** Amounts, dates, services, taxes
- **Excludes:** Full credit card numbers (only last 4 digits retained)

**Payment Records:**
- **Transaction history:** 7 years
- **Payment methods:** While active + 1 year
- **Failed payments:** 2 years

**Credit Card Data:**
- **We don't store:** We use PCI-compliant payment processors (Stripe, PayPal)
- **They store:** According to their retention policies
- **We store:** Last 4 digits, expiration, card type (for display only)

**Tax Documents:**
Retained for 7 years as required by law.

### Support Communications

**Support Tickets:**
- **Active tickets:** Until resolved + 90 days
- **Closed tickets:** 3 years
- **Escalated tickets:** 5 years

**Live Chat Logs:**
- Retained for 2 years
- Used for quality assurance and training

**Phone Call Recordings:**
- Retained for 90 days
- Not recorded without notice
- Only for Enterprise customers with consent

**Email Correspondence:**
- Transactional emails: 1 year
- Support correspondence: 3 years

### Security Logs

**Access Logs:**
- Retained for 2 years
- Includes: Login attempts, IP addresses, timestamps

**Audit Logs:**
- Administrative actions: 5 years
- Configuration changes: 5 years
- Data access logs: 2 years

**Security Incidents:**
- Investigation records: 7 years
- Required for compliance and legal purposes

### Cookie Data

**Session Cookies:**
- Deleted when browser closed
- Or after 24 hours of inactivity

**Preference Cookies:**
- Retained for 1 year
- Or until you clear them

**Analytics Cookies:**
- Retained for 2 years
- Anonymized after 14 months (Google Analytics default)

## Deletion Methods

### Secure Deletion Procedures

**Data at Rest:**
- Overwritten with random data (3-pass DOD 5220.22-M standard)
- Encryption keys destroyed
- Disk sectors zeroed

**Database Deletion:**
- Records marked for deletion
- Overwritten in next vacuum operation
- Removed from indexes

**Backup Deletion:**
- Removed from rolling backups (within 30 days)
- Disaster recovery backups (within 90 days)
- Offsite backups (within 180 days)

**Physical Media:**
- Decommissioned drives physically destroyed
- Certificate of destruction provided
- Per NIST SP 800-88 guidelines

### Automated Deletion

**Scheduled Processes:**
- Daily: Expired session cookies
- Weekly: Temp files and caches
- Monthly: Expired conversation data
- Quarterly: Old API logs and analytics

**Monitoring:**
- Deletion jobs logged
- Failures automatically alerted
- Manual review for exceptions

## User-Initiated Deletion

### Delete Specific Data

**Conversations:**
```
Dashboard > Conversations > Select > Delete
Result: Immediate deletion, 30-day recovery
```

**Documents:**
```
Dashboard > Knowledge Base > Select > Delete
Result: Soft delete, 30-day recovery period
```

**Account Data:**
```
Dashboard > Settings > Privacy > Delete Personal Data
Result: Account remains, personal info removed
```

### Delete Entire Account

**Self-Service:**
```
Dashboard > Settings > Account > Delete Account
Confirmation required
Result: 30-day grace period, then permanent deletion
```

**Via Support:**
```
Email: privacy@example.com
Subject: Account Deletion Request
Required: Email verification
Result: Processing within 5 business days
```

**What's Deleted:**
- Account information
- Conversation history
- Knowledge base documents
- Preferences and settings
- API keys

**What's Retained (Legal Requirements):**
- Billing records (7 years)
- Security logs (2 years)
- Support tickets (3 years)

### Partial Deletion

**Remove PII but Keep Account:**
```
Email: privacy@example.com
Request: "Remove my personal information but keep account active"
Result: Name, email changed to pseudonym
```

Use case: Want to keep data for business but anonymize personal info.

## Legal and Regulatory Requirements

### Compliance

We comply with:
- **GDPR:** EU data protection regulation
- **CCPA:** California privacy law
- **PIPEDA:** Canadian privacy law
- **LGPD:** Brazilian data protection law

**Retention Requirements:**
- Financial records: 7 years
- Tax documents: 7 years
- Employment records: 7 years
- Security incidents: 7 years

### Legal Holds

**If legal proceedings are anticipated:**
- Data preserved beyond normal retention
- Deletion requests may be delayed
- Users notified when possible

**Duration:**
Until legal matter resolved or hold lifted by counsel.

### Regulatory Requests

**Government or law enforcement requests:**
- Data preserved as legally required
- Users notified unless prohibited by law
- Only minimum necessary data disclosed

## Enterprise Data Retention

### Custom Retention Policies

Enterprise customers can configure:

**Extended Retention:**
- Conversations: 1+ years (unlimited option)
- API logs: 1+ years
- Analytics: Custom period

**Immediate Deletion:**
- Zero retention after session ends
- No conversation history stored
- Real-time only

**Geographic Requirements:**
- EU data stays in EU
- Separate retention per region
- Compliance with local laws

### Data Residency

Enterprise customers can specify:
- Where data is stored (US, EU, UK, etc.)
- Where backups are stored
- Where data is processed

**Request:** Contact account manager or email enterprise@example.com

## Data Portability

### Exporting Your Data

**Before Deletion:**
Export data you want to keep.

**What Can Be Exported:**
- Conversation history (JSON, CSV)
- Knowledge base documents (original files)
- Analytics reports (PDF, CSV)
- Account information (JSON)
- API usage logs (JSON)

**How to Export:**
```
Dashboard > Settings > Data Export
Select data types
Click "Generate Export"
Download (link valid for 24 hours)
```

**API Export:**
```bash
GET /api/v1/export/conversations
GET /api/v1/export/documents
GET /api/v1/export/analytics
```

**Timeline:**
- Small accounts (<1 GB): Immediate
- Large accounts (>1 GB): Up to 24 hours
- Enterprise accounts: Custom export process

## Archival and Long-Term Storage

### Archive Tier

**When Data is Archived:**
- After account cancellation (days 31-90)
- After retention period expires
- Before permanent deletion

**Archive Characteristics:**
- Read-only access
- Slower retrieval (may take hours)
- Lower cost storage
- Available via support request only

**Accessing Archived Data:**
1. Email support@example.com
2. Provide account details
3. Specify data needed
4. Delivered within 24-48 hours

### Cold Storage

**Very Old Data:**
- Moved to cold storage after 1 year inactive
- Even slower retrieval (may take days)
- Minimal cost
- Only for legal retention requirements

**Typically Includes:**
- Old financial records
- Historical compliance data
- Legal hold data

## Your Rights

### Right to Deletion (Right to Be Forgotten)

**Request Deletion:**
Email: privacy@example.com

**We Will Delete:**
- Personal information
- Conversation history
- Knowledge base content
- Analytics data (personal)

**We May Retain:**
- Anonymized aggregated data
- Legal requirement data
- Fraud prevention data

**Timeline:**
- Request acknowledged: 48 hours
- Deletion completed: 30 days
- Confirmation sent: After completion

### Right to Restrict Processing

**Limit How We Use Your Data:**
Email: privacy@example.com with restriction request

**Options:**
- Stop processing but retain data
- Store but don't actively use
- Restrict to specific purposes

### Right to Data Portability

**Receive Data in Machine-Readable Format:**
- JSON (structured data)
- CSV (tabular data)
- Original file formats (documents)

## Notification of Deletion

### User Notification

**We Notify You:**
- 7 days before automatic deletion
- When deletion is complete
- If deletion is delayed

**You Notify Us:**
- If you need extended retention
- If you want expedited deletion
- If you need data restored (within recovery period)

### Third-Party Notification

**Service Providers:**
- Instructed to delete when we delete
- Contractually obligated
- Verified via compliance audits

## Data Retention Best Practices

### For Users

**Recommended Actions:**
1. **Export regularly:** Don't rely solely on our retention
2. **Review periodically:** Delete what you don't need
3. **Set reminders:** Before retention periods expire
4. **Understand policies:** Know how long data is kept
5. **Use features:** Enable/disable retention as needed

### For Administrators (Enterprise)

**Best Practices:**
1. **Document policies:** Write your data retention requirements
2. **Coordinate with us:** Ensure our retention meets your needs
3. **Train users:** On deletion procedures
4. **Audit regularly:** Verify deletion working as expected
5. **Legal review:** Consult counsel on retention requirements

## Transparency

### Retention Report

**Available to Enterprise customers:**
Quarterly report showing:
- Data volumes by type
- Retention compliance metrics
- Deletion activity
- Any retention policy violations

**Request:** Contact account manager

### Audit Logs

**Track Retention Activities:**
- When data was created
- When data will expire
- When data was deleted
- Who requested deletion

**Access:** Dashboard > Settings > Security > Audit Logs

## Questions and Support

**Data Retention Questions:**
Email: privacy@example.com
Response time: 3 business days

**Deletion Requests:**
Email: privacy@example.com
Include: Account email, data to delete, reason (optional)

**Enterprise Retention:**
Contact: Account manager or enterprise@example.com

**Legal Requests:**
Email: legal@example.com

**Data Protection Officer:**
Email: dpo@example.com

---

**This policy is part of our Privacy Policy and Terms of Service. It may be updated periodically - check the "Last Updated" date for recent changes.**

**Last Reviewed:** October 28, 2025
**Next Review:** April 28, 2026

