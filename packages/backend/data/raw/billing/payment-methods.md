# Payment Methods Guide

## Accepted Payment Methods

Our platform accepts multiple payment options to provide flexibility for customers worldwide.

### Credit and Debit Cards

**Supported Cards:**
- Visa
- Mastercard
- American Express
- Discover
- JCB (for international customers)

**Adding a Credit Card:**
1. Navigate to Account Settings > Payment Methods
2. Click "Add Credit Card"
3. Enter card number, expiration date, CVV, and billing ZIP code
4. Card will be verified with a $1 temporary authorization (refunded immediately)
5. Set as default payment method if desired

**Security:**
- All card data encrypted using TLS 1.3
- We do not store full card numbers (PCI DSS Level 1 compliant)
- Only last 4 digits shown in your account
- 3D Secure (Verified by Visa, Mastercard SecureCode) supported

### ACH Bank Transfer (US Only)

**For Professional and Enterprise customers**

**Setup Process:**
1. Go to Payment Methods > Add Bank Account
2. Provide routing number and account number
3. Verify with micro-deposits (2 small deposits, verify amounts within 3 business days)
4. ACH payments process in 3-5 business days

**Advantages:**
- Lower processing fees (savings passed to customers on annual plans)
- No card expiration dates to update
- Higher transaction limits

**Limitations:**
- US bank accounts only
- 3-5 day processing time
- Cannot be used for immediate upgrades (card required for instant activation)

### Wire Transfer

**For Enterprise customers with annual contracts**

**Process:**
1. Request wire transfer instructions from billing@example.com
2. Include invoice number in wire transfer reference
3. Payments typically clear in 1-2 business days (international: 3-5 days)

**Wire Transfer Fees:**
- Domestic (US): No fee from our side; bank may charge $15-30
- International: $25 fee applies; correspondent bank fees may apply

### PayPal

**Available for Starter and Professional monthly plans**

**Setup:**
1. Click "Pay with PayPal" during checkout
2. Log in to your PayPal account
3. Authorize recurring payment agreement
4. Return to our platform to confirm

**Notes:**
- PayPal subscriptions can be managed in your PayPal account
- 2-3% processing fee applies (included in pricing)
- To cancel, you must cancel both in our platform AND in PayPal

### Invoice Payment (Net 30)

**Available for Enterprise customers only**

**Requirements:**
- Annual contract minimum $5,000
- Credit application and approval required
- Net 30 payment terms (payment due within 30 days of invoice)

**Application Process:**
1. Contact your account manager or sales@example.com
2. Complete credit application form
3. Provide business references and financial information
4. Approval typically takes 3-5 business days

## Managing Payment Methods

### Setting a Default Payment Method

Your default payment method is charged automatically for recurring subscriptions. To change:

1. Go to Payment Methods
2. Click "Set as Default" next to preferred method
3. Next billing cycle will use new default

### Removing a Payment Method

**For Non-Default Methods:**
- Click "Remove" next to the payment method
- Confirm deletion

**For Default Methods:**
- Must set a different default method first
- Then remove the old method

### Updating Card Information

**When Card is Expiring:**
- You'll receive email notifications 30, 15, and 7 days before expiration
- Add new card and set as default
- Remove expired card after successful charge

**If Card is Lost/Stolen:**
- Add replacement card immediately to avoid service interruption
- Remove compromised card
- Past invoices will still show original last 4 digits for record-keeping

## Automatic Payment (Auto-Pay)

### How Auto-Pay Works

When enabled (default for all paid plans):
1. Invoice generated on billing date
2. Default payment method charged within 24 hours
3. Confirmation email sent upon successful payment
4. Invoice marked as "PAID" in your account

### Auto-Pay Failed Payments

**If payment fails:**
1. Immediate email notification
2. Automatic retry in 3 days
3. If retry fails, second retry in 7 days
4. After 3 failures, manual payment required
5. Account suspended at 30 days if unpaid

**Common Failure Reasons:**
- Insufficient funds
- Expired card
- Card declined by issuer
- Bank fraud protection triggered

### Disabling Auto-Pay

Enterprise customers on invoice terms can disable auto-pay. All other customers must maintain active auto-pay to keep service active.

## Payment Schedule

### Monthly Subscriptions
- Billing date: Same day each month (e.g., if you subscribed on the 15th, billed on 15th of each month)
- If date doesn't exist (e.g., Feb 31st), billing occurs on last day of month
- Due date: 7 days after invoice date

### Annual Subscriptions
- Billed once per year on anniversary of initial subscription
- Due date: 14 days after invoice date
- Renewal reminder sent 60, 30, and 7 days before renewal

### Usage Charges
- Calculated at end of billing period
- Appear on next month's invoice
- Example: October usage overages appear on November 1st invoice

## International Payments

### Currency
All charges in US Dollars (USD). Your bank or card issuer handles currency conversion.

### Foreign Transaction Fees
Your card issuer may charge 1-3% foreign transaction fee. Contact your bank for details.

### VAT/GST
Tax rates vary by country:
- European Union: VAT applies (rates vary by country, 17-27%)
- Australia: 10% GST
- Canada: Provincial sales tax varies (5-15%)
- UK: 20% VAT

**VAT Exemption:** Businesses with valid VAT registration can be exempted. Upload VAT certificate in Account Settings > Tax Information.

## Payment Security

### PCI Compliance
We are PCI DSS Level 1 certified, the highest level of payment card security.

### Data Protection
- Credit card data encrypted in transit and at rest
- Tokenization: We store tokens, not actual card numbers
- Regular security audits by third-party firms
- Zero-knowledge architecture: Staff cannot view card numbers

### Fraud Prevention
- 3D Secure authentication for high-value transactions
- Machine learning fraud detection
- Address Verification Service (AVS)
- CVV verification required

### Suspicious Activity
If we detect unusual payment patterns:
1. Transaction temporarily held
2. Email verification sent to billing contact
3. May require phone verification for high-risk transactions
4. Security holds typically resolve within 2-4 hours

## Refunds and Credits

### Refund Processing Time
- **Credit Card:** 5-10 business days to appear on statement
- **ACH:** 3-7 business days
- **PayPal:** 1-3 business days
- **Wire Transfer:** Contact billing team for instructions

### Partial Refunds
Prorated refunds for downgrades or cancellations:
- Calculated to the day
- Automatically issued as account credit
- Can request cash refund by contacting billing team

### Service Credits
Applied automatically to your account:
- Used first before charging payment method
- No expiration date
- Transferable if you upgrade or downgrade plans
- Cannot be redeemed for cash

## Payment Receipts

### Email Receipts
Sent automatically to all billing contacts when payment processes successfully. Includes:
- Payment amount
- Payment date
- Last 4 digits of payment method
- Invoice number
- Downloadable PDF receipt

### Downloading Receipts
Available in Billing > Payment History:
- Export as PDF
- Export as CSV (for accounting software)
- Available for 7 years

## Troubleshooting Payment Issues

### "Payment Declined" Error

**Immediate Actions:**
1. Verify card has sufficient funds/credit
2. Check expiration date
3. Confirm billing ZIP code is correct
4. Contact your card issuer (number on back of card)

**Common Decline Reasons:**
- Card issuer fraud protection
- International transaction blocked
- Daily spending limit exceeded
- Card not activated for online purchases

### "Invalid Card" Error
- Check for typos in card number
- Verify CVV is correct (3 digits on back, 4 for Amex)
- Ensure card is not expired

### "3D Secure Failed" Error
- Check for text message or email from your bank
- May need to approve transaction in your banking app
- Some banks require enabling 3D Secure feature

### Payment Processing Delays
- Credit card payments: Instant authorization, settlement in 1-2 days
- ACH payments: 3-5 business days to clear
- If payment shows "pending" for >5 days, contact support

## Contact Billing Support

**Email:** billing@example.com (24-48 hour response)
**Phone:** 1-800-555-CSAI (Mon-Fri 9am-5pm EST)
**Live Chat:** Available to Enterprise customers 24/7

Include in your inquiry:
- Account number
- Payment method (last 4 digits)
- Invoice number (if applicable)
- Description of issue

Enterprise customers: Contact your dedicated account manager for priority assistance.

