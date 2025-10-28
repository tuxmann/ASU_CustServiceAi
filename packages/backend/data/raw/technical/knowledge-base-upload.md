# Knowledge Base Document Upload Guide

## Overview

The Knowledge Base allows you to upload custom documents that the AI agents use to answer domain-specific questions. This guide covers how to upload, manage, and optimize your knowledge base documents.

## Supported File Types

- **PDF** (.pdf) - Recommended for formatted documents
- **Plain Text** (.txt) - Simple text files
- **Markdown** (.md) - Formatted text with markdown syntax
- **Microsoft Word** (.docx) - Word documents
- **HTML** (.html) - Web pages

**Maximum File Size:** 10 MB per file

**Total Storage:**
- Starter: 1 GB (100 documents)
- Professional: 10 GB (1,000 documents)
- Enterprise: Unlimited

## Uploading Documents

### Via Dashboard

1. Log into platform.example.com
2. Navigate to Knowledge Base
3. Click "Upload Documents"
4. Select category: Billing, Technical, or Policy
5. Choose files or drag-and-drop
6. Add metadata (optional):
   - Title (auto-generated from filename if not provided)
   - Description
   - Tags
   - Effective date
7. Click "Upload"

**Processing Time:** 10-60 seconds per document depending on size

### Via API

**Single File Upload:**
```bash
curl -X POST https://api.platform.example.com/v1/knowledge-base/documents \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -F "file=@/path/to/document.pdf" \
  -F "category=billing" \
  -F "title=Pricing Guide" \
  -F "tags=pricing,plans,billing"
```

**Response:**
```json
{
  "id": "doc_abc123",
  "filename": "pricing-guide.pdf",
  "category": "billing",
  "size_bytes": 245678,
  "status": "processing",
  "uploaded_at": "2025-10-28T10:00:00Z"
}
```

**Bulk Upload:**
```python
import requests
import os

API_KEY = "your_api_key"
API_URL = "https://api.platform.example.com/v1/knowledge-base/documents"

def upload_directory(directory, category):
    headers = {"Authorization": f"Bearer {API_KEY}"}
    
    for filename in os.listdir(directory):
        if filename.endswith(('.pdf', '.txt', '.md', '.docx')):
            filepath = os.path.join(directory, filename)
            
            with open(filepath, 'rb') as f:
                files = {'file': f}
                data = {'category': category}
                
                response = requests.post(API_URL, headers=headers, files=files, data=data)
                
                if response.status_code == 200:
                    print(f"✓ Uploaded: {filename}")
                else:
                    print(f"✗ Failed: {filename} - {response.text}")

upload_directory('./documents/billing', 'billing')
```

## Document Categories

### Billing
Documents related to pricing, payments, invoices, subscriptions

**Examples:**
- Pricing plans
- Payment methods guide
- Invoice explanations
- Refund policies
- Subscription terms

### Technical
Technical documentation, troubleshooting guides, API docs

**Examples:**
- API documentation
- Integration guides
- Troubleshooting steps
- Error code references
- System requirements

### Policy
Company policies, terms of service, legal documents

**Examples:**
- Terms of Service
- Privacy Policy
- Acceptable Use Policy
- Data Retention Policy
- Security policies

## Document Processing

### What Happens After Upload

1. **Validation:** File type and size checked
2. **Text Extraction:** Content extracted from file
3. **Chunking:** Document split into semantic chunks (500-1000 tokens)
4. **Embedding Generation:** Vector embeddings created for each chunk
5. **Indexing:** Chunks indexed in vector database
6. **Status Update:** Document marked as "ready"

**Processing Status:**
- `uploading` - File being uploaded
- `processing` - Extracting text and generating embeddings
- `ready` - Available for AI queries
- `failed` - Processing error occurred

### Checking Processing Status

**Via Dashboard:**
Knowledge Base > Documents > Status column

**Via API:**
```bash
curl https://api.platform.example.com/v1/knowledge-base/documents/doc_abc123 \
  -H "Authorization: Bearer YOUR_API_KEY"
```

**Response:**
```json
{
  "id": "doc_abc123",
  "filename": "pricing-guide.pdf",
  "status": "ready",
  "chunks_created": 47,
  "processing_time_ms": 12450,
  "error": null
}
```

## Best Practices

### Document Quality

**DO:**
- ✓ Use clear, concise language
- ✓ Include relevant keywords
- ✓ Structure with headings and sections
- ✓ Keep documents focused on single topic
- ✓ Update documents when information changes

**DON'T:**
- ✗ Upload duplicate content
- ✗ Include excessive formatting
- ✗ Use images for text content (extract text first)
- ✗ Upload very large files (split into smaller docs)
- ✗ Use overly technical jargon without explanations

### File Naming

**Good:**
- `pricing-plans-2025.pdf`
- `api-authentication-guide.md`
- `refund-policy-updated.txt`

**Bad:**
- `document1.pdf`
- `final_FINAL_v3.docx`
- `untitled.txt`

### Document Organization

**Tip 1:** Use consistent naming conventions
```
billing-pricing-plans.pdf
billing-payment-methods.pdf
billing-invoice-guide.pdf
```

**Tip 2:** Version your documents
```
privacy-policy-v2.0-2025.pdf
```

**Tip 3:** Use tags for cross-referencing
```
Tags: pricing, enterprise, annual-contracts
```

## Managing Documents

### Updating Documents

**Replace Document:**
1. Upload new version with same name
2. Old version automatically archived
3. New version processed
4. Agents use new version once "ready"

**Via API:**
```bash
curl -X PUT https://api.platform.example.com/v1/knowledge-base/documents/doc_abc123 \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -F "file=@/path/to/updated-document.pdf"
```

### Deleting Documents

**Soft Delete (Recommended):**
Document archived but retained for 30 days

**Hard Delete:**
Document permanently removed immediately

**Via Dashboard:**
Knowledge Base > Documents > Select > Delete

**Via API:**
```bash
# Soft delete
curl -X DELETE https://api.platform.example.com/v1/knowledge-base/documents/doc_abc123 \
  -H "Authorization: Bearer YOUR_API_KEY"

# Hard delete
curl -X DELETE https://api.platform.example.com/v1/knowledge-base/documents/doc_abc123?hard=true \
  -H "Authorization: Bearer YOUR_API_KEY"
```

### Searching Documents

**Full-Text Search:**
```bash
curl "https://api.platform.example.com/v1/knowledge-base/search?q=refund+policy" \
  -H "Authorization: Bearer YOUR_API_KEY"
```

**Filter by Category:**
```bash
curl "https://api.platform.example.com/v1/knowledge-base/documents?category=billing" \
  -H "Authorization: Bearer YOUR_API_KEY"
```

## Troubleshooting

### Upload Fails

**Error: "File too large"**
- Maximum 10 MB per file
- Split large PDFs into smaller files
- Compress images in documents

**Error: "Unsupported file type"**
- Only PDF, TXT, MD, DOCX, HTML supported
- Convert other formats before uploading

**Error: "Text extraction failed"**
- PDF may be image-based (no selectable text)
- Use OCR tool to extract text first
- Save as text file and upload

### Document Not Appearing in Answers

**Possible Causes:**
1. Document still processing (check status)
2. Query not semantically related to document content
3. Other documents ranked higher in relevance
4. Document in wrong category

**Solutions:**
- Wait for processing to complete
- Improve document content with relevant keywords
- Add metadata and tags
- Review document category assignment

### Slow Processing

**Large documents take longer:**
- 1 MB document: ~10-15 seconds
- 5 MB document: ~30-45 seconds
- 10 MB document: ~60+ seconds

**If stuck in "processing" for >5 minutes:**
Contact support with document ID

## Limits and Quotas

### Document Limits by Plan

| Plan | Max Documents | Max Storage | File Size |
|------|---------------|-------------|-----------|
| Starter | 100 | 1 GB | 10 MB |
| Professional | 1,000 | 10 GB | 10 MB |
| Enterprise | Unlimited | Unlimited | 10 MB |

### API Rate Limits

- **Upload:** 10 documents per minute
- **Delete:** 20 documents per minute
- **List/Search:** 100 requests per minute

## Advanced Features

### Document Metadata

```json
{
  "title": "Enterprise Pricing Guide",
  "description": "Detailed pricing for enterprise customers",
  "category": "billing",
  "tags": ["enterprise", "pricing", "custom"],
  "effective_date": "2025-01-01",
  "expiration_date": "2025-12-31",
  "version": "2.0",
  "author": "Sales Team",
  "language": "en"
}
```

### Semantic Search Testing

Test how well your documents match queries:

**Dashboard:** Knowledge Base > Test Search

Enter test query and see:
- Which documents matched
- Relevance scores
- Chunks retrieved
- Why they were selected

**API:**
```bash
curl -X POST https://api.platform.example.com/v1/knowledge-base/test-search \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -d '{"query": "How do I cancel my subscription?", "top_k": 5}'
```

### Document Analytics

View document usage:
- Number of times referenced in answers
- Which queries retrieve each document
- Average relevance scores
- Last used timestamp

**Dashboard:** Knowledge Base > Analytics

## Getting Help

**Documentation:** https://docs.platform.example.com/knowledge-base

**Support:**
- Email: support@example.com
- Chat: Available in dashboard
- Forum: community.platform.example.com

**Include in support request:**
- Document ID (if applicable)
- Error message
- File type and size
- What you were trying to do

