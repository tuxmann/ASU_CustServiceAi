# Epic 2: Data Pipeline & Vector Database

**Epic Goal**: Create a data ingestion pipeline that processes mock customer service documents, generates vector embeddings, and loads them into a persistent ChromaDB database. This epic delivers a populated knowledge base ready for RAG queries.

## Story 2.1: Create Mock Customer Service Documents

**As a** developer, **I want** realistic mock documents for each agent domain, **so that** I can test retrieval strategies with representative data.

**Acceptance Criteria:**

1. `packages/backend/data/raw/` directory contains three subdirectories: `billing/`, `technical/`, `policy/`
2. Billing documents (5-10 files): pricing tables, invoice explanations, payment policies
3. Technical documents (10-15 files): troubleshooting guides, API documentation, bug reports, forum posts
4. Policy documents (3-5 files): Terms of Service, Privacy Policy, Refund Policy, Data Retention Policy
5. All documents are markdown or text files with realistic customer service content
6. Total content volume: 50-100KB of text across all domains
7. Documents include varied language patterns and query-answerable content

## Story 2.2: Implement Vector Embedding Generation

**As a** developer, **I want** to generate vector embeddings from text documents, **so that** I can perform semantic similarity searches for RAG.

**Acceptance Criteria:**

1. `packages/backend/src/ingestion/embedder.py` module created
2. Function to chunk documents into appropriate sizes (500-1000 tokens with overlap)
3. Integration with OpenAI embeddings API (`text-embedding-ada-002`) or AWS Bedrock Titan Embeddings
4. Batch processing of multiple documents with progress logging
5. Error handling for API failures with retry logic
6. Embeddings include metadata: source file, chunk index, document type, agent domain
7. Unit tests verify chunking logic and metadata structure

## Story 2.3: ChromaDB Setup and Data Loading

**As a** developer, **I want** to load vector embeddings into a persistent ChromaDB instance, **so that** agents can query the knowledge base efficiently.

**Acceptance Criteria:**

1. `packages/backend/src/ingestion/vector_store.py` module for ChromaDB operations
2. ChromaDB configured to persist to `packages/backend/data/chroma_db/`
3. Separate collections created: `billing_docs`, `technical_docs`, `policy_docs`
4. Function to load embeddings with metadata into appropriate collections
5. Verification queries confirm documents are searchable by semantic similarity
6. Script `packages/backend/scripts/ingest_data.py` orchestrates full pipeline
7. Running `python scripts/ingest_data.py` successfully populates ChromaDB with all mock documents
8. Query performance: similarity searches return results in <200ms

## Story 2.4: Data Pipeline Testing and Validation

**As a** developer, **I want** to verify the data pipeline produces correct embeddings and retrievals, **so that** I can trust the knowledge base for agent queries.

**Acceptance Criteria:**

1. Sample queries for each domain return relevant documents
2. Semantic search accuracy validated: similar concepts retrieve related documents
3. Metadata filtering works: can query by agent domain
4. Edge cases handled: empty documents, special characters, very long documents
5. Integration test verifies end-to-end pipeline from raw docs to searchable vectors
6. Documentation in `packages/backend/data/README.md` explains data structure and ingestion process

