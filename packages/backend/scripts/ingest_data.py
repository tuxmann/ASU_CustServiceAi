#!/usr/bin/env python3
"""
Data Ingestion Pipeline Script

This script orchestrates the full data ingestion pipeline:
1. Read documents from data/raw/{billing,technical,policy}
2. Chunk documents into appropriate sizes
3. Generate vector embeddings
4. Load into ChromaDB collections
5. Verify searchability

Usage:
    python scripts/ingest_data.py
    python scripts/ingest_data.py --reset  # Reset collections first
    python scripts/ingest_data.py --verify-only  # Only verify existing data
"""

import sys
import os
import argparse
import time
from pathlib import Path
from typing import Dict, List

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.ingestion.embedder import (
    DocumentChunker,
    EmbeddingGenerator,
    chunk_documents_from_directory,
    EmbeddedChunk,
)
from src.ingestion.vector_store import (
    VectorStore,
    create_vector_store,
    load_embeddings_into_store,
    verify_vector_store,
)

# Configure logging
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def parse_args():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="Ingest documents into ChromaDB vector store"
    )
    parser.add_argument(
        "--data-dir",
        type=str,
        default="./data/raw",
        help="Directory containing raw documents",
    )
    parser.add_argument(
        "--chroma-dir",
        type=str,
        default="./data/chroma_db",
        help="Directory for ChromaDB persistence",
    )
    parser.add_argument(
        "--openai-key",
        type=str,
        default=None,
        help="OpenAI API key (or set OPENAI_API_KEY env var)",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Reset collections before ingestion",
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="Only verify existing data, don't ingest",
    )
    parser.add_argument(
        "--skip-embeddings",
        action="store_true",
        help="Skip embedding generation (use for testing chunking only)",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=100,
        help="Batch size for embedding generation",
    )

    return parser.parse_args()


def chunk_all_documents(data_dir: Path) -> Dict[str, List]:
    """
    Chunk all documents in data directory.

    Args:
        data_dir: Path to data/raw directory

    Returns:
        Dictionary mapping domain to list of chunks
    """
    logger.info("=" * 60)
    logger.info("STEP 1: CHUNKING DOCUMENTS")
    logger.info("=" * 60)

    chunker = DocumentChunker(
        target_tokens=750, max_tokens=1000, overlap_tokens=100
    )

    all_chunks = {}
    domains = ["billing", "technical", "policy"]

    for domain in domains:
        domain_dir = data_dir / domain

        if not domain_dir.exists():
            logger.warning(f"Directory not found: {domain_dir}")
            all_chunks[domain] = []
            continue

        logger.info(f"\nProcessing {domain} documents...")
        try:
            chunks_by_domain = chunk_documents_from_directory(domain_dir, chunker)
            all_chunks.update(chunks_by_domain)

            total_tokens = sum(chunk.token_count for chunk in chunks_by_domain[domain])
            avg_tokens = (
                total_tokens // len(chunks_by_domain[domain])
                if chunks_by_domain[domain]
                else 0
            )

            logger.info(
                f"✓ {domain.title()}: {len(chunks_by_domain[domain])} chunks "
                f"(avg {avg_tokens} tokens/chunk)"
            )

        except Exception as e:
            logger.error(f"Failed to chunk {domain} documents: {e}")
            all_chunks[domain] = []

    total_chunks = sum(len(chunks) for chunks in all_chunks.values())
    logger.info(f"\n✓ Total chunks created: {total_chunks}")

    return all_chunks


def generate_embeddings_with_generator(
    chunks_by_domain: Dict[str, List], api_key: str, batch_size: int
) -> tuple[Dict[str, List[EmbeddedChunk]], EmbeddingGenerator]:
    """
    Generate embeddings for all chunks and return generator.

    Args:
        chunks_by_domain: Dictionary mapping domain to chunks
        api_key: OpenAI API key
        batch_size: Batch size for generation

    Returns:
        Tuple of (dictionary mapping domain to embedded chunks, EmbeddingGenerator instance)
    """
    logger.info("\n" + "=" * 60)
    logger.info("STEP 2: GENERATING EMBEDDINGS")
    logger.info("=" * 60)

    generator = EmbeddingGenerator(
        api_key=api_key, model="text-embedding-ada-002", batch_size=batch_size
    )

    all_embeddings = {}

    for domain, chunks in chunks_by_domain.items():
        if not chunks:
            logger.info(f"\nSkipping {domain} (no chunks)")
            all_embeddings[domain] = []
            continue

        logger.info(f"\nGenerating embeddings for {domain} ({len(chunks)} chunks)...")

        start_time = time.time()

        try:
            embedded_chunks = generator.generate_embeddings(chunks, show_progress=True)
            all_embeddings[domain] = embedded_chunks

            elapsed = time.time() - start_time
            logger.info(
                f"✓ {domain.title()}: {len(embedded_chunks)} embeddings "
                f"in {elapsed:.1f}s ({len(embedded_chunks)/elapsed:.1f} chunks/sec)"
            )

        except Exception as e:
            logger.error(f"Failed to generate embeddings for {domain}: {e}")
            all_embeddings[domain] = []

    total_embeddings = sum(len(embs) for embs in all_embeddings.values())
    logger.info(f"\n✓ Total embeddings generated: {total_embeddings}")

    return all_embeddings, generator


def load_into_vectorstore(
    embeddings_by_domain: Dict[str, List[EmbeddedChunk]],
    chroma_dir: Path,
    reset: bool = False,
) -> VectorStore:
    """
    Load embeddings into ChromaDB.

    Args:
        embeddings_by_domain: Dictionary mapping domain to embedded chunks
        chroma_dir: ChromaDB persistence directory
        reset: Whether to reset collections first

    Returns:
        VectorStore instance
    """
    logger.info("\n" + "=" * 60)
    logger.info("STEP 3: LOADING INTO CHROMADB")
    logger.info("=" * 60)

    # Create vector store
    vector_store = create_vector_store(persist_directory=str(chroma_dir))

    # Reset if requested
    if reset:
        logger.info("\nResetting all collections...")
        vector_store.reset_all_collections()
        vector_store.create_collections()
        logger.info("✓ Collections reset")

    # Load embeddings
    logger.info("\nLoading embeddings into collections...")
    results = load_embeddings_into_store(
        vector_store=vector_store,
        embeddings_by_domain=embeddings_by_domain,
        batch_size=100,
    )

    # Summary
    logger.info("\nLoading Summary:")
    for domain, count in results.items():
        logger.info(f"  {domain.title()}: {count} chunks loaded")

    total_loaded = sum(results.values())
    logger.info(f"✓ Total chunks loaded: {total_loaded}")

    return vector_store


def verify_ingestion(vector_store: VectorStore, embedding_generator: EmbeddingGenerator = None) -> bool:
    """
    Verify the ingestion was successful.

    Args:
        vector_store: VectorStore instance
        embedding_generator: Optional EmbeddingGenerator for query tests

    Returns:
        True if verification passes
    """
    logger.info("\n" + "=" * 60)
    logger.info("STEP 4: VERIFICATION")
    logger.info("=" * 60)

    # Get collection stats
    logger.info("\nCollection Statistics:")
    stats = vector_store.get_all_stats()

    for domain in ["billing", "technical", "policy"]:
        if domain in stats:
            logger.info(
                f"  {domain.title()}: {stats[domain]['count']} documents"
            )

    logger.info(f"\n  Total: {stats.get('total_documents', 0)} documents")

    # Verify collections
    logger.info("\nVerifying searchability...")
    verification_passed = verify_vector_store(vector_store)

    if verification_passed:
        logger.info("\n✓ All verifications passed!")
    else:
        logger.error("\n✗ Some verifications failed")

    # Test sample queries (if embedding generator provided)
    if embedding_generator:
        logger.info("\nSample Query Tests:")
        test_queries = {
            "billing": [
                "What are your pricing plans?",
                "How do I upgrade my subscription?",
                "What payment methods do you accept?",
            ],
            "technical": [
                "How do I authenticate with the API?",
                "Why is my connection timing out?",
                "How do I set up webhooks?",
            ],
            "policy": [
                "What is your refund policy?",
                "How do you handle my data?",
                "What are the terms of service?",
            ],
        }

        for domain, queries in test_queries.items():
            logger.info(f"\n{domain.title()} Queries:")

            for query in queries:
                try:
                    # Generate query embedding
                    query_embedding = embedding_generator.generate_embedding_for_query(query)

                    # Search with embedding
                    results = vector_store.search(
                        query=query,
                        agent_domain=domain,
                        n_results=2,
                        query_embedding=query_embedding,
                    )

                    if results["results"]:
                        top_result = results["results"][0]
                        doc_type = top_result["metadata"].get("document_type", "unknown")
                        snippet = top_result["document"][:100] + "..."

                        logger.info(
                            f"  Q: {query}\n"
                            f"     → {doc_type} ({results['query_time_ms']:.1f}ms)\n"
                            f"     → {snippet}"
                        )
                    else:
                        logger.warning(f"  Q: {query}\n     → No results")

                except Exception as e:
                    logger.error(f"  Q: {query}\n     → Error: {e}")
    else:
        logger.info("\nSkipping query tests (no embedding generator provided)")

    return verification_passed


def main():
    """Main execution function"""
    args = parse_args()

    # Get API key
    api_key = args.openai_key or os.getenv("OPENAI_API_KEY")

    if not api_key and not args.skip_embeddings and not args.verify_only:
        logger.error(
            "OpenAI API key required. Set OPENAI_API_KEY environment variable "
            "or use --openai-key argument"
        )
        sys.exit(1)

    # Setup paths
    data_dir = Path(args.data_dir)
    chroma_dir = Path(args.chroma_dir)

    logger.info("=" * 60)
    logger.info("DATA INGESTION PIPELINE")
    logger.info("=" * 60)
    logger.info(f"Data directory: {data_dir.absolute()}")
    logger.info(f"ChromaDB directory: {chroma_dir.absolute()}")
    logger.info(f"Reset collections: {args.reset}")
    logger.info(f"Verify only: {args.verify_only}")
    logger.info("=" * 60)

    start_time = time.time()

    try:
        # Verify-only mode
        if args.verify_only:
            logger.info("\nVerify-only mode: Loading existing vector store...")
            vector_store = create_vector_store(persist_directory=str(chroma_dir))

            # Create embedding generator if API key available
            generator = None
            if api_key:
                generator = EmbeddingGenerator(api_key=api_key)

            success = verify_ingestion(vector_store, generator)
            sys.exit(0 if success else 1)

        # Step 1: Chunk documents
        chunks_by_domain = chunk_all_documents(data_dir)

        if sum(len(chunks) for chunks in chunks_by_domain.values()) == 0:
            logger.error("No chunks created. Check data directory.")
            sys.exit(1)

        # Step 2: Generate embeddings (unless skipped)
        if args.skip_embeddings:
            logger.info("\nSkipping embedding generation (--skip-embeddings)")
            logger.info("Pipeline stopped after chunking.")
            sys.exit(0)

        embeddings_by_domain, generator = generate_embeddings_with_generator(
            chunks_by_domain, api_key, args.batch_size
        )

        if sum(len(embs) for embs in embeddings_by_domain.values()) == 0:
            logger.error("No embeddings generated.")
            sys.exit(1)

        # Step 3: Load into vector store
        vector_store = load_into_vectorstore(
            embeddings_by_domain, chroma_dir, reset=args.reset
        )

        # Step 4: Verify (reuse embedding generator from step 2)
        success = verify_ingestion(vector_store, generator)

        # Summary
        elapsed = time.time() - start_time
        logger.info("\n" + "=" * 60)
        logger.info("PIPELINE COMPLETE")
        logger.info("=" * 60)
        logger.info(f"Total time: {elapsed:.1f}s")
        logger.info(f"Status: {'SUCCESS' if success else 'FAILED'}")
        logger.info("=" * 60)

        sys.exit(0 if success else 1)

    except KeyboardInterrupt:
        logger.warning("\nPipeline interrupted by user")
        sys.exit(130)

    except Exception as e:
        logger.error(f"\nPipeline failed with error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()

