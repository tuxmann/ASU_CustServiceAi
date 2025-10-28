# Enterprise Billing Guide

## Enterprise Plan Overview

Enterprise plans are custom-tailored for large organizations requiring unlimited usage, advanced features, dedicated support, and flexible contract terms.

### What Makes Enterprise Different

**Unlimited Usage:**
- No query limits (unlimited AI conversations)
- No API request limits
- Unlimited agent seats
- Unlimited knowledge base documents
- Unlimited conversation history retention

**Custom Pricing:**
Based on your specific needs rather than one-size-fits-all tiers

**Dedicated Support:**
- Named account manager
- 24/7 phone, email, and chat support
- Priority feature requests
- Quarterly business reviews

**Flexible Contract Terms:**
- Annual or multi-year contracts
- Custom payment schedules
- Volume discounts
- Multiple billing entities for global organizations

## Enterprise Pricing Model

### Base Components

**1. Platform Fee**
Monthly or annual base platform access fee covering:
- Core AI assistant functionality
- Infrastructure and hosting
- Standard feature set
- Security and compliance certifications

Typical Range: $2,000 - $5,000/month

**2. Usage Tier Pricing**
While usage is "unlimited," pricing tiers based on expected volume:

**Tier 1:** Up to 50,000 queries/month - $3,500/month
**Tier 2:** Up to 200,000 queries/month - $8,000/month
**Tier 3:** Up to 500,000 queries/month - $15,000/month
**Tier 4:** 500,000+ queries/month - Custom pricing

True unlimited with no overage charges, but tier determines base rate.

**3. Support Level**
- **Standard:** 24/7 support, 4-hour response - Included
- **Premium:** Dedicated Slack channel, 1-hour response - +$1,000/month
- **White Glove:** On-site support, 15-minute response - +$5,000/month

**4. Custom Features**
- White-label/custom branding: $2,500 one-time
- On-premise deployment: $50,000 setup + $5,000/month
- Custom integrations: $5,000 - $25,000 per integration
- Custom AI model training: $10,000 - $100,000
- Data residency (specific region): +$2,000/month

### Example Enterprise Pricing

**Scenario: Mid-Size Corporation**
- 150,000 queries/month expected
- 25 agent seats
- Standard support
- Custom Salesforce integration
- Multi-language support

**Pricing:**
```
Base Platform Fee                      $3,000/month
Tier 2 Usage (up to 200k queries)      $8,000/month
Custom Salesforce Integration         $15,000 one-time
White-label Branding                   $2,500 one-time

Annual Contract:
Monthly: $11,000 × 12 = $132,000
One-time setup: $17,500
Year 1 Total: $149,500

Annual prepay discount (10%): -$14,950
Year 1 Final: $134,550 ($11,213/month effective)
```

**Scenario: Large Enterprise**
- 600,000 queries/month expected
- 200 agent seats
- Premium support with dedicated Slack
- EU data residency
- SSO/SAML integration
- Custom SLA (99.95% uptime)

**Pricing:**
```
Base Platform Fee                      $5,000/month
Tier 4 Custom Usage                   $20,000/month
Premium Support                        $1,000/month
EU Data Residency                      $2,000/month
SSO Integration                        $8,000 one-time

Annual Contract:
Monthly: $28,000 × 12 = $336,000
One-time setup: $8,000
Year 1 Total: $344,000

Multi-year discount (3-year, 15%): -$51,600
3-Year Total: $292,400/year ($24,367/month)
```

## Contract Terms

### Contract Length Options

**Annual (12 months):**
- Standard minimum for Enterprise
- 30-day termination notice required
- Annual renewal with 60-day price change notice

**Multi-Year (2-3 years):**
- Additional discounts: 5% (2-year), 10% (3-year)
- Price lock for contract duration
- Termination clause with 90-day notice + early termination fee

**Evergreen (Month-to-Month):**
- Available after initial annual contract
- 90-day termination notice
- Annual price adjustment possible (60-day notice)

### Payment Terms

**Standard Options:**

**1. Annual Prepayment:**
- Full year paid upfront
- 10% discount applied
- Preferred method for most enterprises
- One invoice per year

**2. Quarterly Prepayment:**
- Payment every 3 months
- 5% discount applied
- Four invoices per year
- Good for budget cycle alignment

**3. Monthly Invoicing (Net 30):**
- Invoice issued monthly
- Payment due within 30 days
- No prepayment discount
- Requires credit approval

**4. Custom Payment Schedule:**
- Align with your fiscal year
- Milestone-based payments
- Quarterly or semi-annual
- Negotiated case-by-case

### Payment Methods

**Accepted for Enterprise:**
- ACH Bank Transfer (US)
- Wire Transfer (domestic and international)
- Corporate Credit Card (not recommended for large amounts)
- Check (add 10 days to payment processing)

**Purchase Orders:**
- PO required before service activation
- We'll include PO number on all invoices
- PO must cover full contract value
- Amendment process for mid-contract changes

## Invoicing for Enterprise

### Custom Invoice Templates

**Standard Enterprise Invoice Includes:**
- Company logo and billing address
- PO number prominently displayed
- Itemized breakdown by service component
- Contract reference number
- Payment terms (Net 30, Net 60, etc.)
- Wire transfer instructions
- Separate line items for one-time vs. recurring

**Sample Invoice Structure:**
```
INVOICE #ENT-2025-0342
PO #: 45678-2025-IT-SERVICES
Contract: ENT-2024-1234
Period: November 2025

Recurring Charges:
  Platform Base Fee                    $5,000.00
  Tier 4 Usage (600k queries)        $20,000.00
  Premium Support                      $1,000.00
  EU Data Residency                    $2,000.00
  
One-Time Charges:
  Additional Integration Setup         $5,000.00

Subtotal                              $33,000.00
Sales Tax (if applicable)                $0.00
                                     -----------
Total Due (Net 30)                    $33,000.00

Due Date: December 15, 2025
```

### Multiple Legal Entities

**For global enterprises with multiple subsidiaries:**

**Option 1: Consolidated Billing**
- Single master invoice to parent company
- Usage broken down by subsidiary
- One payment for all entities
- Simplifies accounting

**Option 2: Separate Invoices**
- Each subsidiary invoiced separately
- Separate POs per entity
- Local currency options available
- Separate payment from each entity

**Option 3: Hybrid**
- Master agreement with parent
- Individual invoices to subsidiaries
- Consolidated reporting
- Flexible payment responsibility

### Invoice Delivery

**Methods:**
- Email (PDF) to all billing contacts
- Automated upload to your AP system via integration
- Physical mail (if required for compliance)
- EDI (Electronic Data Interchange) for automated processing

**Billing Contacts:**
Add unlimited billing contacts:
- Primary AP contact
- Backup AP contact
- Budget owner
- Department heads
- Auditors

## Enterprise-Specific Billing Features

### True-Up Reconciliation

**For Usage-Based Tiers:**

At contract anniversary, we compare:
- **Estimated usage** (basis for pricing tier)
- **Actual usage** (what you actually used)

**If actual usage is higher than estimated:**
- Option A: True-up payment for overage
- Option B: Renegotiate tier for next contract year
- No surprise charges; discussed in advance

**If actual usage is lower:**
- Option A: Credit toward next year
- Option B: Reduce tier and pricing for next year

**Example:**
```
Contract: Tier 2 (up to 200k queries) at $8,000/month
Actual Usage: 180k queries/month average
Result: No true-up, you're within tier

Contract: Tier 2 (up to 200k queries) at $8,000/month
Actual Usage: 250k queries/month average
Result: Should have been Tier 3 ($12,000/month)
True-up: ($12,000 - $8,000) × 12 = $48,000
```

**Mitigation:**
We review usage quarterly and recommend tier adjustments before true-up becomes significant.

### Committed Use Discounts

**Volume Commitments:**
Commit to minimum usage levels for enhanced discounts:

- Commit to 1M queries/year: +5% discount
- Commit to 5M queries/year: +10% discount
- Commit to 10M+ queries/year: +15% discount

**Requirements:**
- Annual prepayment required
- If usage falls short, no refund (you pay for committed amount)
- If usage exceeds, additional usage at discounted rate

### Reserved Capacity

**For mission-critical applications:**

Reserve dedicated infrastructure:
- Guaranteed compute resources
- Isolated tenancy option
- No shared resource contention
- Priority processing during peak times

**Pricing:**
- +20-40% over standard Enterprise pricing
- Based on reserved capacity level
- Appropriate for 24/7 customer-facing services

## Enterprise Support and SLAs

### Service Level Agreements

**Standard SLA (Included):**
- 99.9% uptime guarantee
- Monthly uptime measurement
- Credit: 10% of monthly fee per 0.1% below 99.9%

**Premium SLA (+$2,000/month):**
- 99.95% uptime guarantee
- Credit: 25% of monthly fee per 0.1% below 99.95%
- Priority incident response
- Dedicated status page

**Custom SLA (Negotiated):**
- Up to 99.99% uptime
- Custom credit terms
- Response time guarantees
- Resolution time commitments

### Support Response Times

**Standard Enterprise:**
- Critical (system down): 1 hour
- High (major functionality impaired): 4 hours
- Medium (minor functionality issue): 1 business day
- Low (questions, feature requests): 2 business days

**Premium Support:**
- Critical: 15 minutes
- High: 1 hour
- Medium: 4 hours
- Low: 8 hours

**Channels:**
- Phone: 24/7 hotline
- Email: Monitored 24/7
- Chat: In-app or dedicated Slack channel
- On-site: Available for White Glove support

### Quarterly Business Reviews

**Included for all Enterprise customers:**

**Agenda:**
1. Usage review and trends
2. Feature utilization analysis
3. Cost optimization recommendations
4. Upcoming feature roadmap
5. Support ticket review
6. Success metrics and KPIs
7. Renewal discussion (if approaching)

**Attendees:**
- Your account manager
- Technical solutions architect
- Product manager
- Your stakeholders (IT, business owners)

**Deliverables:**
- QBR presentation deck
- Detailed usage report
- Recommendations document
- Action item list with owners

## Contract Amendments and Changes

### Mid-Contract Upgrades

**Adding Services:**
Process for adding features mid-contract:

1. Submit change request to account manager
2. Pricing quote provided (prorated for remainder of contract)
3. Contract amendment drafted
4. PO amendment if required
5. Implementation begins upon approval

**Prorated Example:**
```
Original Contract: $10,000/month for 12 months
Month 4: Add EU data residency (+$2,000/month)
Months remaining: 8

Amendment charges:
  Prorated: $2,000 × 8 months = $16,000
  New monthly going forward: $12,000/month
```

### Seat Additions

**Unlike Starter/Professional, Enterprise seat additions are different:**

**Small Additions (1-25 seats):**
- No additional charge (unlimited seats included)
- Just notify account manager
- Provision immediately

**Large Additions (25+ seats):**
- May trigger usage tier review
- Evaluate if pricing tier should adjust
- Typically still no per-seat charge, but overall contract may adjust at renewal

### Scaling Down

**Reducing Services Mid-Contract:**

**Not Permitted (typically):**
Enterprise contracts are commitments. You cannot reduce services or pricing during the contract term.

**Exception:**
Significant business changes (merger, acquisition, bankruptcy) may allow renegotiation.

**At Renewal:**
Reduce services, lower tier, decrease pricing as appropriate for new contract.

## International and Multi-Currency

### Currency Options

**Standard:** All pricing in USD

**Available for Enterprise:**
- EUR (Euro)
- GBP (British Pound)
- CAD (Canadian Dollar)
- AUD (Australian Dollar)
- JPY (Japanese Yen)

**Currency Lock:**
Exchange rate locked at contract signing for duration of contract term.

### VAT and International Tax

**EU Customers:**
- Reverse charge mechanism for VAT-registered businesses
- Provide valid VAT number
- Invoice shows: "VAT will be accounted for by the recipient"

**UK Customers:**
- Similar to EU, provide UK VAT registration
- 20% VAT applies if not VAT-registered

**Other Countries:**
- Tax treatment varies by country
- Consult your local tax advisor
- We provide documentation to support tax filings

### Data Residency

**Default:** US data centers (AWS US-East, US-West)

**Available:**
- EU (Frankfurt, Dublin)
- UK (London)
- Canada (Montreal)
- Australia (Sydney)
- Custom regions (additional setup required)

**Pricing:**
+$2,000 - $5,000/month depending on region

**Compliance:**
Supports GDPR, CCPA, HIPAA (with BAA), SOC 2 Type II

## Enterprise Billing Support

### Dedicated Account Management

**Your Account Manager Handles:**
- All billing questions and invoice issues
- Contract amendments and changes
- Usage analysis and tier recommendations
- Payment schedule negotiations
- Multi-entity coordination
- Escalations and priority issues

**Direct Contact:**
- Email: Direct email address of your account manager
- Phone: Direct dial + mobile for urgent issues
- Slack: Shared channel (Premium support)
- Meetings: Quarterly + ad-hoc as needed

### Finance Team Contacts

**For urgent billing issues:**
- Enterprise Billing: enterprise-billing@example.com
- Collections (past due): enterprise-collections@example.com
- Contracts: contracts@example.com
- Finance VP: Available for executive escalations

**Response Times:**
- Account Manager: 2-4 hours
- Billing Team: Same business day
- Executive Escalation: Within 1 hour

## Renewal Process

### Timeline

**12 Months Before Expiration:**
- Quarterly business reviews begin including renewal discussion
- Usage trends analyzed
- Tier recommendations provided

**6 Months Before:**
- Formal renewal conversation begins
- Pricing review (same, increase, or decrease based on usage)
- New features or services discussed

**90 Days Before:**
- Renewal proposal presented
- Negotiation period begins
- Contract terms finalized

**60 Days Before:**
- Final contract signed
- PO submitted for next contract year
- Transition planning if services change

**30 Days Before:**
- Confirmation of renewal
- Payment schedule confirmed
- Automatic renewal unless canceled

### Renewal Pricing

**Price Increases:**
- CPI adjustment typical (2-5% annually)
- 60-day notice of price changes
- Can lock in multi-year to avoid increases

**Price Decreases:**
- If usage significantly decreased
- If services being reduced
- Competitive match considerations

**Price Holds:**
- Multi-year contracts lock pricing
- Long-term customers may get grandfathered rates
- Negotiate at renewal

## Termination and Offboarding

### Contract Termination

**Notice Required:**
- Annual contracts: 90 days before expiration
- Multi-year: 90 days before expiration (or pay early termination fee)
- Evergreen: 90 days rolling notice

**Early Termination:**
- Within first 60 days: Pro-rated refund minus 25%
- After 60 days: Early termination fee = 25% of remaining contract value
- Force majeure clauses may apply

### Data Retention After Termination

**0-30 Days:**
- Full account access (read-only)
- Export all data (conversations, knowledge base, analytics)
- Download invoices and contracts

**30-90 Days:**
- Account suspended
- Data archived and accessible via support request
- Must submit export request

**After 90 Days:**
- Data permanently deleted
- Cannot be recovered
- Compliance with data retention policies

### Offboarding Support

**Included:**
- Data export assistance (all formats)
- Knowledge transfer to new provider
- Integration disconnection support
- Final usage and billing report
- Exit interview (optional)

## FAQ for Enterprise Customers

**Q: Can we negotiate custom terms?**
Yes, nearly everything is negotiable for Enterprise contracts. Discuss your needs with your account manager or sales team.

**Q: What's the minimum contract value for Enterprise?**
Typically $50,000 annually, but varies based on requirements. Contact sales for assessment.

**Q: Can we start small and grow into Enterprise?**
Yes. Start on Professional, upgrade to Enterprise when your needs match Enterprise benefits (typically around $2,500/month in recurring charges).

**Q: Do you offer month-to-month Enterprise?**
Only after completing initial annual contract. New Enterprise customers require 12-month minimum.

**Q: Can we pilot Enterprise features before committing?**
Yes, we offer 30-60 day pilot programs for qualified prospects. Contact sales to arrange.

**Q: What if we outgrow our tier mid-contract?**
No overage charges. We'll discuss moving to higher tier at your next renewal. Significant growth may trigger mid-contract pricing discussion.

**Q: Can we transfer our contract if acquired?**
Yes, contracts typically transfer to acquiring company. New company can renegotiate terms or continue under existing contract.

**Q: Do you offer partner or reseller pricing?**
Yes, separate partner program available. Contact partners@example.com for information.

## Contact Enterprise Sales and Support

**New Enterprise Inquiries:**
- Email: enterprise@example.com
- Phone: 1-800-555-CSAI, option 3
- Schedule demo: platform.example.com/enterprise

**Existing Enterprise Customers:**
- Contact your dedicated account manager (direct contact info provided)
- Backup: enterprise-support@example.com
- Emergency: 24/7 hotline provided in welcome packet

**Enterprise Contracts and Legal:**
- Email: contracts@example.com
- Phone: Available through account manager
- Office hours: Mon-Fri, 9am-5pm EST

**Average Response Times:**
- Account Manager: 2-4 hours
- Enterprise Support: 1 hour (critical), 4 hours (non-critical)
- Sales Inquiries: Same business day

