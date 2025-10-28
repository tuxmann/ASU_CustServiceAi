# Data Ingestion Scripts

## Overview

This directory contains scripts for ingesting documents into the ChromaDB vector store.

## Main Script: `ingest_data.py`

Full pipeline orchestration from raw documents to searchable ChromaDB collections.

### Quick Start

```bash
# Set your OpenAI API key
export OPENAI_API_KEY="your-api-key-here"

# Run full pipeline
python scripts/ingest_data.py

# Reset and reingest
python scripts/ingest_data.py --reset
```

### Common Usage

```bash
# Verify existing data
python scripts/ingest_data.py --verify-only

# Test chunking only (no API calls)
python scripts/ingest_data.py --skip-embeddings

# Custom directories
python scripts/ingest_data.py \
  --data-dir ./custom/data \
  --chroma-dir ./custom/chroma

# Adjust batch size for API rate limits
python scripts/ingest_data.py --batch-size 50
```

### Command-Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--data-dir` | Source documents directory | `./data/raw` |
| `--chroma-dir` | ChromaDB persistence directory | `./data/chroma_db` |
| `--openai-key` | OpenAI API key | `$OPENAI_API_KEY` |
| `--reset` | Reset collections before loading | `False` |
| `--verify-only` | Only verify, don't ingest | `False` |
| `--skip-embeddings` | Test chunking only | `False` |
| `--batch-size` | Embedding batch size | `100` |

### Pipeline Steps

1. **Chunking** - Read and chunk documents from `data/raw/{billing,technical,policy}`
2. **Embedding** - Generate vector embeddings using OpenAI API
3. **Loading** - Load into ChromaDB collections (`billing_docs`, `technical_docs`, `policy_docs`)
4. **Verification** - Verify data and run sample queries

### Expected Output

```
============================================================
DATA INGESTION PIPELINE
============================================================
Data directory: /path/to/data/raw
ChromaDB directory: /path/to/data/chroma_db
...

============================================================
STEP 1: CHUNKING DOCUMENTS
============================================================
Processing billing documents...
✓ Billing: 31 chunks (avg 672 tokens/chunk)
...
✓ Total chunks created: 98

============================================================
STEP 2: GENERATING EMBEDDINGS
============================================================
Generating embeddings for billing (31 chunks)...
Processing batch 1/1 (31 chunks)
✓ Billing: 31 embeddings in 3.2s (9.7 chunks/sec)
...

============================================================
STEP 3: LOADING INTO CHROMADB
============================================================
Loading batch 1/1 (31 chunks) into billing_docs
✓ Total chunks loaded: 98

============================================================
STEP 4: VERIFICATION
============================================================
Collection Statistics:
  Billing: 31 documents
  Technical: 48 documents
  Policy: 19 documents
  Total: 98 documents

✓ All verifications passed!
...

============================================================
PIPELINE COMPLETE
============================================================
Total time: 45.2s
Status: SUCCESS
```

### Error Handling

The script continues on non-fatal errors:
- Skips failed documents during chunking
- Continues with next batch if embedding fails
- Reports summary of successes/failures

### Exit Codes

- `0` - Success
- `1` - Pipeline failure or verification failed
- `130` - Interrupted by user (Ctrl+C)

## Requirements

### Python Packages

See `packages/backend/requirements.txt`:
- `openai>=1.12.0` - Embedding generation
- `chromadb>=0.4.22` - Vector store
- `tiktoken>=0.5.2` - Token counting
- See requirements.txt for full list

### Environment

```bash
# Required for embedding generation
export OPENAI_API_KEY="your-key"

# Optional configuration
export EMBEDDING_MODEL="text-embedding-ada-002"
export EMBEDDING_BATCH_SIZE="100"
```

## Data Structure

### Input: Raw Documents

```
packages/backend/data/raw/
├── billing/
│   ├── pricing-plans.md
│   ├── payment-methods.md
│   └── ...
├── technical/
│   ├── api-authentication.md
│   └── ...
└── policy/
    ├── terms-of-service.md
    └── ...
```

### Output: ChromaDB Collections

```
packages/backend/data/chroma_db/
└── [ChromaDB internal files]
```

Access via:
```python
from src.ingestion.vector_store import create_vector_store
vector_store = create_vector_store("./data/chroma_db")
```

## Troubleshooting

### "OpenAI API key required"
Set `OPENAI_API_KEY` environment variable or use `--openai-key` argument.

### "No chunks created"
Check that `--data-dir` contains subdirectories (billing/technical/policy) with `.md` files.

### Rate limiting errors
Reduce `--batch-size` to avoid OpenAI API rate limits.

### "Directory does not exist"
The script creates directories automatically. Check file permissions.

### Performance issues
- Adjust `--batch-size` for optimal throughput
- Large documents may take longer to chunk
- Network latency affects embedding generation

## Development

### Testing

```bash
# Run integration tests
pytest tests/ingestion/test_vector_store.py -v

# Test script without API calls
python scripts/ingest_data.py --skip-embeddings
```

### Adding New Domains

1. Add documents to `data/raw/{new_domain}/`
2. Update `chunk_all_documents()` to include new domain
3. Update collection creation in `vector_store.py`

## See Also

- `STORY_2.3_COMPLETE.md` - Implementation details
- `src/ingestion/vector_store.py` - VectorStore class
- `src/ingestion/embedder.py` - DocumentChunker and EmbeddingGenerator
- `tests/ingestion/test_vector_store.py` - Test suite
