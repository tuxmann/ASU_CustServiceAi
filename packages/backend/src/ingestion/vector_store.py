"""
ChromaDB Vector Store Module

This module handles:
1. ChromaDB initialization with persistent storage
2. Collection creation and management (billing, technical, policy)
3. Loading embeddings with metadata
4. Semantic similarity search
5. Collection statistics and verification
"""

import logging
import time
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import asdict

import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions

from .embedder import EmbeddedChunk, DocumentChunk

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class VectorStore:
    """
    Manages ChromaDB vector store for document embeddings.
    
    Features:
    - Persistent storage
    - Multiple collections for different agent domains
    - Metadata filtering
    - Semantic similarity search
    """

    def __init__(
        self,
        persist_directory: str = "./data/chroma_db",
        collection_prefix: str = "",
    ):
        """
        Initialize ChromaDB vector store.

        Args:
            persist_directory: Directory for persistent storage
            collection_prefix: Optional prefix for collection names (for testing)
        """
        self.persist_directory = Path(persist_directory)
        self.collection_prefix = collection_prefix

        # Ensure directory exists
        self.persist_directory.mkdir(parents=True, exist_ok=True)

        # Initialize ChromaDB client with persistence
        self.client = chromadb.PersistentClient(
            path=str(self.persist_directory),
            settings=Settings(
                anonymized_telemetry=False,
            )
        )

        # Collection names
        self.collection_names = {
            "billing": f"{collection_prefix}billing_docs",
            "technical": f"{collection_prefix}technical_docs",
            "policy": f"{collection_prefix}policy_docs",
        }

        # Initialize collections
        self.collections: Dict[str, chromadb.Collection] = {}

        logger.info(
            f"Initialized VectorStore with persist_directory: {self.persist_directory}"
        )

    def create_collections(self) -> None:
        """Create or get collections for each agent domain."""
        for domain, collection_name in self.collection_names.items():
            try:
                # Get or create collection
                collection = self.client.get_or_create_collection(
                    name=collection_name,
                    metadata={"domain": domain, "description": f"{domain.title()} documents"},
                )
                self.collections[domain] = collection
                
                logger.info(
                    f"Collection '{collection_name}' ready "
                    f"(count: {collection.count()})"
                )
            except Exception as e:
                logger.error(f"Failed to create collection '{collection_name}': {e}")
                raise

    def load_embeddings(
        self,
        embedded_chunks: List[EmbeddedChunk],
        agent_domain: str,
        batch_size: int = 100,
        show_progress: bool = True,
    ) -> int:
        """
        Load embedded chunks into appropriate collection.

        Args:
            embedded_chunks: List of EmbeddedChunk objects
            agent_domain: Target domain ('billing', 'technical', 'policy')
            batch_size: Number of chunks to load per batch
            show_progress: Whether to log progress

        Returns:
            Number of chunks successfully loaded
        """
        if agent_domain not in self.collections:
            raise ValueError(
                f"Unknown agent domain: {agent_domain}. "
                f"Valid domains: {list(self.collections.keys())}"
            )

        collection = self.collections[agent_domain]
        total_loaded = 0

        # Prepare data for ChromaDB
        ids: List[str] = []
        embeddings: List[List[float]] = []
        documents: List[str] = []
        metadatas: List[Dict[str, Any]] = []

        for ec in embedded_chunks:
            # Generate unique ID
            chunk_id = f"{ec.chunk.source_file}_{ec.chunk.chunk_index}"
            ids.append(chunk_id)

            # Add embedding
            embeddings.append(ec.embedding)

            # Add document text
            documents.append(ec.chunk.text)

            # Prepare metadata
            metadata = {
                "source_file": ec.chunk.source_file,
                "chunk_index": ec.chunk.chunk_index,
                "document_type": ec.chunk.document_type,
                "agent_domain": ec.chunk.agent_domain,
                "token_count": ec.chunk.token_count,
                "filename": ec.chunk.metadata.get("filename", ""),
                "embedding_model": ec.embedding_model,
                "created_at": ec.created_at,
            }
            metadatas.append(metadata)

        # Load in batches
        total_batches = (len(ids) + batch_size - 1) // batch_size

        for batch_idx in range(0, len(ids), batch_size):
            batch_num = batch_idx // batch_size + 1
            end_idx = min(batch_idx + batch_size, len(ids))

            if show_progress:
                logger.info(
                    f"Loading batch {batch_num}/{total_batches} "
                    f"({end_idx - batch_idx} chunks) into {agent_domain}_docs"
                )

            try:
                collection.add(
                    ids=ids[batch_idx:end_idx],
                    embeddings=embeddings[batch_idx:end_idx],
                    documents=documents[batch_idx:end_idx],
                    metadatas=metadatas[batch_idx:end_idx],
                )

                total_loaded += end_idx - batch_idx

                if show_progress:
                    logger.info(
                        f"✓ Batch {batch_num}/{total_batches} loaded "
                        f"({total_loaded}/{len(ids)} total)"
                    )

            except Exception as e:
                logger.error(f"Failed to load batch {batch_num}: {e}")
                # Continue with next batch
                continue

        logger.info(
            f"Successfully loaded {total_loaded}/{len(embedded_chunks)} chunks "
            f"into {agent_domain}_docs collection"
        )

        return total_loaded

    def search(
        self,
        query: str,
        agent_domain: str,
        n_results: int = 5,
        where: Optional[Dict[str, Any]] = None,
        query_embedding: Optional[List[float]] = None,
    ) -> Dict[str, Any]:
        """
        Search for similar documents using semantic similarity.

        Args:
            query: Query text (for logging/display purposes)
            agent_domain: Domain to search in
            n_results: Number of results to return
            where: Metadata filter (e.g., {"document_type": "pricing"})
            query_embedding: Pre-computed query embedding (REQUIRED for production use)

        Returns:
            Dictionary with search results

        Note:
            For production use with OpenAI embeddings, always provide query_embedding.
            Text-based search uses ChromaDB's default embedding function which may
            have different dimensions (384) than OpenAI embeddings (1536).
        """
        if agent_domain not in self.collections:
            raise ValueError(f"Unknown agent domain: {agent_domain}")

        if not query_embedding:
            raise ValueError(
                "query_embedding is required. Generate embeddings using "
                "EmbeddingGenerator.generate_embedding_for_query() before searching."
            )

        collection = self.collections[agent_domain]

        start_time = time.time()

        try:
            # Use provided embedding
            results = collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=where,
            )

            query_time_ms = (time.time() - start_time) * 1000

            # Format results
            formatted_results = {
                "query": query,
                "agent_domain": agent_domain,
                "n_results": len(results["ids"][0]) if results["ids"] else 0,
                "query_time_ms": round(query_time_ms, 2),
                "results": [],
            }

            if results["ids"] and results["ids"][0]:
                for i in range(len(results["ids"][0])):
                    result = {
                        "id": results["ids"][0][i],
                        "document": results["documents"][0][i],
                        "metadata": results["metadatas"][0][i],
                        "distance": results["distances"][0][i] if "distances" in results else None,
                    }
                    formatted_results["results"].append(result)

            logger.info(
                f"Search completed in {query_time_ms:.2f}ms, "
                f"found {formatted_results['n_results']} results"
            )

            return formatted_results

        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise

    def get_collection_stats(self, agent_domain: str) -> Dict[str, Any]:
        """
        Get statistics for a collection.

        Args:
            agent_domain: Domain to get stats for

        Returns:
            Dictionary with collection statistics
        """
        if agent_domain not in self.collections:
            raise ValueError(f"Unknown agent domain: {agent_domain}")

        collection = self.collections[agent_domain]

        stats = {
            "name": collection.name,
            "count": collection.count(),
            "metadata": collection.metadata,
        }

        # Get sample documents
        if stats["count"] > 0:
            sample = collection.peek(limit=3)
            stats["sample_ids"] = sample["ids"][:3] if sample["ids"] else []

        return stats

    def get_all_stats(self) -> Dict[str, Any]:
        """Get statistics for all collections."""
        all_stats = {}

        for domain in self.collections:
            all_stats[domain] = self.get_collection_stats(domain)

        total_documents = sum(stats["count"] for stats in all_stats.values())
        all_stats["total_documents"] = total_documents

        return all_stats

    def verify_collections(self) -> Dict[str, bool]:
        """
        Verify that all collections are properly set up and queryable.

        Returns:
            Dictionary mapping domain to verification status
        """
        verification = {}

        for domain in self.collections:
            try:
                collection = self.collections[domain]
                count = collection.count()

                if count > 0:
                    # Try a simple query
                    results = collection.query(
                        query_texts=["test query"],
                        n_results=1,
                    )
                    verification[domain] = len(results["ids"][0]) > 0 if results["ids"] else False
                else:
                    verification[domain] = True  # Empty collection is valid
                    logger.warning(f"Collection {domain} is empty")

            except Exception as e:
                logger.error(f"Verification failed for {domain}: {e}")
                verification[domain] = False

        return verification

    def delete_collection(self, agent_domain: str) -> None:
        """
        Delete a collection (useful for testing).

        Args:
            agent_domain: Domain collection to delete
        """
        if agent_domain not in self.collection_names:
            raise ValueError(f"Unknown agent domain: {agent_domain}")

        collection_name = self.collection_names[agent_domain]

        try:
            self.client.delete_collection(name=collection_name)
            if agent_domain in self.collections:
                del self.collections[agent_domain]
            logger.info(f"Deleted collection: {collection_name}")
        except Exception as e:
            logger.error(f"Failed to delete collection {collection_name}: {e}")
            raise

    def reset_all_collections(self) -> None:
        """Delete all collections (useful for testing/reset)."""
        for domain in list(self.collection_names.keys()):
            try:
                self.delete_collection(domain)
            except Exception as e:
                logger.warning(f"Could not delete {domain}: {e}")

        self.collections = {}
        logger.info("All collections reset")


def create_vector_store(persist_directory: str = "./data/chroma_db") -> VectorStore:
    """
    Factory function to create and initialize a VectorStore.

    Args:
        persist_directory: Directory for persistent storage

    Returns:
        Initialized VectorStore instance
    """
    store = VectorStore(persist_directory=persist_directory)
    store.create_collections()
    return store


def load_embeddings_into_store(
    vector_store: VectorStore,
    embeddings_by_domain: Dict[str, List[EmbeddedChunk]],
    batch_size: int = 100,
) -> Dict[str, int]:
    """
    Load embeddings for multiple domains into vector store.

    Args:
        vector_store: VectorStore instance
        embeddings_by_domain: Dictionary mapping domain to list of embedded chunks
        batch_size: Batch size for loading

    Returns:
        Dictionary mapping domain to number of chunks loaded
    """
    results = {}

    for domain, embedded_chunks in embeddings_by_domain.items():
        if not embedded_chunks:
            logger.warning(f"No embeddings for domain: {domain}")
            results[domain] = 0
            continue

        try:
            count = vector_store.load_embeddings(
                embedded_chunks=embedded_chunks,
                agent_domain=domain,
                batch_size=batch_size,
                show_progress=True,
            )
            results[domain] = count
        except Exception as e:
            logger.error(f"Failed to load embeddings for {domain}: {e}")
            results[domain] = 0

    return results


def verify_vector_store(vector_store: VectorStore) -> bool:
    """
    Verify vector store is working correctly.

    Args:
        vector_store: VectorStore instance

    Returns:
        True if all verifications pass
    """
    logger.info("Verifying vector store...")

    all_passed = True

    for domain in ["billing", "technical", "policy"]:
        try:
            collection = vector_store.collections.get(domain)
            if not collection:
                logger.warning(f"✗ {domain.title()} collection not found")
                all_passed = False
                continue

            count = collection.count()

            if count > 0:
                # Try to peek at documents (doesn't require embedding)
                sample = collection.peek(limit=1)
                if sample and sample["ids"]:
                    logger.info(
                        f"✓ {domain.title()} verification passed "
                        f"({count} documents)"
                    )
                else:
                    logger.warning(f"✗ {domain.title()} verification failed: Could not peek")
                    all_passed = False
            else:
                logger.warning(f"✗ {domain.title()} is empty")
                all_passed = False

        except Exception as e:
            logger.error(f"✗ {domain.title()} verification failed: {e}")
            all_passed = False

    return all_passed

