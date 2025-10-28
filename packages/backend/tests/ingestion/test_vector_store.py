"""
Integration tests for ChromaDB vector store.

Tests AC8: Integration test verifies chromaDB operations
"""

import pytest
import time
from pathlib import Path
from unittest.mock import Mock, patch

from src.ingestion.vector_store import (
    VectorStore,
    create_vector_store,
    load_embeddings_into_store,
    verify_vector_store,
)
from src.ingestion.embedder import DocumentChunk, EmbeddedChunk


# Fixtures


@pytest.fixture
def test_chroma_dir(tmp_path):
    """Create temporary ChromaDB directory"""
    chroma_dir = tmp_path / "test_chroma"
    chroma_dir.mkdir()
    return chroma_dir


@pytest.fixture
def vector_store(test_chroma_dir):
    """Create a test vector store with unique collection names"""
    store = VectorStore(
        persist_directory=str(test_chroma_dir),
        collection_prefix="test_",
    )
    store.create_collections()
    yield store
    # Cleanup
    try:
        store.reset_all_collections()
    except:
        pass


@pytest.fixture
def sample_embedded_chunks():
    """Create sample embedded chunks for testing"""
    chunks = []

    for i in range(5):
        chunk = DocumentChunk(
            text=f"This is test document {i} about billing and pricing plans.",
            chunk_index=i,
            source_file=f"test_{i}.md",
            document_type="test-doc",
            agent_domain="billing",
            token_count=10 + i,
            metadata={"filename": f"test_{i}.md"},
        )

        # Create fake embedding (1536 dimensions)
        embedding = [0.1 * (i + 1)] * 1536

        embedded_chunk = EmbeddedChunk(
            chunk=chunk,
            embedding=embedding,
            embedding_model="text-embedding-ada-002",
            created_at=time.time(),
        )

        chunks.append(embedded_chunk)

    return chunks


# VectorStore Tests


class TestVectorStore:
    """Tests for VectorStore class"""

    def test_initialization(self, test_chroma_dir):
        """Test vector store initializes correctly"""
        store = VectorStore(persist_directory=str(test_chroma_dir))

        assert store.persist_directory == test_chroma_dir
        assert store.client is not None
        assert len(store.collection_names) == 3
        assert "billing" in store.collection_names
        assert "technical" in store.collection_names
        assert "policy" in store.collection_names

    def test_create_collections(self, test_chroma_dir):
        """Test collection creation"""
        store = VectorStore(persist_directory=str(test_chroma_dir))
        store.create_collections()

        assert len(store.collections) == 3
        assert "billing" in store.collections
        assert "technical" in store.collections
        assert "policy" in store.collections

    def test_load_embeddings(self, vector_store, sample_embedded_chunks):
        """Test loading embeddings into collection"""
        count = vector_store.load_embeddings(
            embedded_chunks=sample_embedded_chunks,
            agent_domain="billing",
            show_progress=False,
        )

        assert count == len(sample_embedded_chunks)
        assert vector_store.collections["billing"].count() == len(sample_embedded_chunks)

    def test_load_embeddings_batch_processing(self, vector_store):
        """Test batch processing when loading embeddings"""
        # Create many chunks to test batching
        chunks = []
        for i in range(150):  # More than default batch size
            chunk = DocumentChunk(
                text=f"Document {i}",
                chunk_index=i,
                source_file="test.md",
                document_type="test",
                agent_domain="technical",
                token_count=5,
                metadata={},
            )
            embedded = EmbeddedChunk(
                chunk=chunk,
                embedding=[0.1] * 1536,
                embedding_model="test",
                created_at=time.time(),
            )
            chunks.append(embedded)

        count = vector_store.load_embeddings(
            embedded_chunks=chunks,
            agent_domain="technical",
            batch_size=50,
            show_progress=False,
        )

        assert count == 150
        assert vector_store.collections["technical"].count() == 150

    def test_search_basic(self, vector_store, sample_embedded_chunks):
        """Test basic search functionality"""
        # Load data first
        vector_store.load_embeddings(
            sample_embedded_chunks, "billing", show_progress=False
        )

        # Search with query embedding
        query_embedding = [0.15] * 1536
        results = vector_store.search(
            query="pricing plans",
            agent_domain="billing",
            n_results=3,
            query_embedding=query_embedding,
        )

        assert results["agent_domain"] == "billing"
        assert results["n_results"] > 0
        assert len(results["results"]) > 0
        assert "query_time_ms" in results

    def test_search_performance(self, vector_store, sample_embedded_chunks):
        """Test that searches complete within performance target (<200ms)"""
        # Load data
        vector_store.load_embeddings(
            sample_embedded_chunks, "billing", show_progress=False
        )

        # Perform search with embedding
        query_embedding = [0.15] * 1536
        results = vector_store.search(
            query="billing information",
            agent_domain="billing",
            n_results=5,
            query_embedding=query_embedding,
        )

        # Verify performance (AC8: <200ms)
        assert results["query_time_ms"] < 200, f"Query took {results['query_time_ms']}ms (target: <200ms)"

    def test_search_with_metadata_filter(self, vector_store):
        """Test search with metadata filtering"""
        # Create chunks with different document types
        chunks = []
        for doc_type in ["pricing", "refund", "payment"]:
            chunk = DocumentChunk(
                text=f"Information about {doc_type}",
                chunk_index=0,
                source_file=f"{doc_type}.md",
                document_type=doc_type,
                agent_domain="billing",
                token_count=5,
                metadata={},
            )
            embedded = EmbeddedChunk(
                chunk=chunk,
                embedding=[0.1] * 1536,
                embedding_model="test",
                created_at=time.time(),
            )
            chunks.append(embedded)

        vector_store.load_embeddings(chunks, "billing", show_progress=False)

        # Search with filter and embedding
        query_embedding = [0.1] * 1536
        results = vector_store.search(
            query="information",
            agent_domain="billing",
            n_results=5,
            where={"document_type": "pricing"},
            query_embedding=query_embedding,
        )

        # All results should match filter
        for result in results["results"]:
            assert result["metadata"]["document_type"] == "pricing"

    def test_search_with_precomputed_embedding(self, vector_store, sample_embedded_chunks):
        """Test search using precomputed query embedding"""
        vector_store.load_embeddings(
            sample_embedded_chunks, "billing", show_progress=False
        )

        # Use a known embedding
        query_embedding = [0.15] * 1536

        results = vector_store.search(
            query="",  # Ignored when embedding provided
            agent_domain="billing",
            n_results=3,
            query_embedding=query_embedding,
        )

        assert results["n_results"] > 0

    def test_get_collection_stats(self, vector_store, sample_embedded_chunks):
        """Test retrieving collection statistics"""
        vector_store.load_embeddings(
            sample_embedded_chunks, "billing", show_progress=False
        )

        stats = vector_store.get_collection_stats("billing")

        assert stats["count"] == len(sample_embedded_chunks)
        assert "name" in stats
        assert "metadata" in stats
        assert "sample_ids" in stats

    def test_get_all_stats(self, vector_store, sample_embedded_chunks):
        """Test retrieving all collection statistics"""
        # Load into multiple collections
        vector_store.load_embeddings(
            sample_embedded_chunks, "billing", show_progress=False
        )

        # Create technical chunks
        tech_chunks = [sample_embedded_chunks[0]]  # Just one for testing
        tech_chunks[0].chunk.agent_domain = "technical"

        vector_store.load_embeddings(tech_chunks, "technical", show_progress=False)

        # Get all stats
        stats = vector_store.get_all_stats()

        assert "billing" in stats
        assert "technical" in stats
        assert "policy" in stats
        assert "total_documents" in stats
        assert stats["total_documents"] == len(sample_embedded_chunks) + 1

    def test_verify_collections(self, vector_store, sample_embedded_chunks):
        """Test collection verification"""
        # Load data
        vector_store.load_embeddings(
            sample_embedded_chunks, "billing", show_progress=False
        )

        # Verify
        verification = vector_store.verify_collections()

        assert isinstance(verification, dict)
        assert "billing" in verification
        # Note: verification now just checks collection existence and document count

    def test_delete_collection(self, vector_store, sample_embedded_chunks):
        """Test collection deletion"""
        # Load data
        vector_store.load_embeddings(
            sample_embedded_chunks, "billing", show_progress=False
        )

        assert "billing" in vector_store.collections

        # Delete
        vector_store.delete_collection("billing")

        assert "billing" not in vector_store.collections

    def test_reset_all_collections(self, vector_store, sample_embedded_chunks):
        """Test resetting all collections"""
        # Load data into multiple collections
        vector_store.load_embeddings(
            sample_embedded_chunks, "billing", show_progress=False
        )

        # Reset
        vector_store.reset_all_collections()

        assert len(vector_store.collections) == 0

    def test_invalid_domain(self, vector_store):
        """Test error handling for invalid domain"""
        with pytest.raises(ValueError, match="Unknown agent domain"):
            vector_store.search(
                query="test",
                agent_domain="invalid_domain",
                n_results=5,
            )


# Helper Function Tests


class TestHelperFunctions:
    """Tests for helper functions"""

    def test_create_vector_store(self, test_chroma_dir):
        """Test factory function"""
        store = create_vector_store(persist_directory=str(test_chroma_dir))

        assert isinstance(store, VectorStore)
        assert len(store.collections) == 3

    def test_load_embeddings_into_store(self, vector_store, sample_embedded_chunks):
        """Test batch loading helper"""
        embeddings_by_domain = {
            "billing": sample_embedded_chunks[:3],
            "technical": sample_embedded_chunks[3:4],
            "policy": sample_embedded_chunks[4:5],
        }

        results = load_embeddings_into_store(
            vector_store=vector_store,
            embeddings_by_domain=embeddings_by_domain,
            batch_size=50,
        )

        assert results["billing"] == 3
        assert results["technical"] == 1
        assert results["policy"] == 1

    def test_verify_vector_store(self, vector_store, sample_embedded_chunks):
        """Test verification helper"""
        # Load some data
        vector_store.load_embeddings(
            sample_embedded_chunks, "billing", show_progress=False
        )

        # Verify - should work even with only one collection populated
        # (verification checks if collections exist and are queryable)
        verification = verify_vector_store(vector_store)

        # May return False if other collections are empty, but should not crash
        assert isinstance(verification, bool)


# Integration Tests


class TestIntegration:
    """End-to-end integration tests"""

    def test_full_pipeline_simulation(self, vector_store):
        """Test simulating the full pipeline"""
        # Create chunks for each domain
        all_embeddings = {}

        for domain in ["billing", "technical", "policy"]:
            chunks = []
            for i in range(3):
                chunk = DocumentChunk(
                    text=f"{domain} document {i} with relevant content",
                    chunk_index=i,
                    source_file=f"{domain}_{i}.md",
                    document_type=f"{domain}-doc",
                    agent_domain=domain,
                    token_count=8,
                    metadata={"filename": f"{domain}_{i}.md"},
                )
                embedded = EmbeddedChunk(
                    chunk=chunk,
                    embedding=[0.1 * (i + 1)] * 1536,
                    embedding_model="text-embedding-ada-002",
                    created_at=time.time(),
                )
                chunks.append(embedded)

            all_embeddings[domain] = chunks

        # Load all
        results = load_embeddings_into_store(vector_store, all_embeddings)

        # Verify counts
        assert results["billing"] == 3
        assert results["technical"] == 3
        assert results["policy"] == 3

        # Test searches in each domain
        for domain in ["billing", "technical", "policy"]:
            query_embedding = [0.12] * 1536
            search_results = vector_store.search(
                query=f"{domain} information",
                agent_domain=domain,
                n_results=2,
                query_embedding=query_embedding,
            )

            assert search_results["n_results"] > 0
            assert search_results["query_time_ms"] < 200

    def test_persistence(self, test_chroma_dir, sample_embedded_chunks):
        """Test that data persists across VectorStore instances"""
        # Create first store and load data
        store1 = VectorStore(persist_directory=str(test_chroma_dir))
        store1.create_collections()
        store1.load_embeddings(
            sample_embedded_chunks, "billing", show_progress=False
        )

        initial_count = store1.collections["billing"].count()
        assert initial_count == len(sample_embedded_chunks)

        # Create second store (should load persisted data)
        store2 = VectorStore(persist_directory=str(test_chroma_dir))
        store2.create_collections()

        persisted_count = store2.collections["billing"].count()
        assert persisted_count == initial_count

    def test_multiple_document_types_same_domain(self, vector_store):
        """Test handling multiple document types in same domain"""
        # Create chunks with different document types
        doc_types = ["pricing", "refund", "payment", "subscription"]
        chunks = []

        for doc_type in doc_types:
            for i in range(2):
                chunk = DocumentChunk(
                    text=f"{doc_type} information document {i}",
                    chunk_index=i,
                    source_file=f"{doc_type}_{i}.md",
                    document_type=doc_type,
                    agent_domain="billing",
                    token_count=6,
                    metadata={"filename": f"{doc_type}_{i}.md"},
                )
                embedded = EmbeddedChunk(
                    chunk=chunk,
                    embedding=[0.1] * 1536,
                    embedding_model="test",
                    created_at=time.time(),
                )
                chunks.append(embedded)

        # Load all
        vector_store.load_embeddings(chunks, "billing", show_progress=False)

        # Verify total count
        assert vector_store.collections["billing"].count() == len(chunks)

        # Search for specific document type
        query_embedding = [0.1] * 1536
        results = vector_store.search(
            query="information",
            agent_domain="billing",
            n_results=10,
            where={"document_type": "pricing"},
            query_embedding=query_embedding,
        )

        # Should only return pricing documents
        assert all(
            r["metadata"]["document_type"] == "pricing" for r in results["results"]
        )


# Performance Tests


@pytest.mark.slow
class TestPerformance:
    """Performance-related tests"""

    def test_large_scale_loading(self, vector_store):
        """Test loading many chunks"""
        # Create 500 chunks
        chunks = []
        for i in range(500):
            chunk = DocumentChunk(
                text=f"Document {i} with content about billing",
                chunk_index=i,
                source_file="large.md",
                document_type="test",
                agent_domain="billing",
                token_count=7,
                metadata={},
            )
            embedded = EmbeddedChunk(
                chunk=chunk,
                embedding=[0.1] * 1536,
                embedding_model="test",
                created_at=time.time(),
            )
            chunks.append(embedded)

        # Load
        start = time.time()
        count = vector_store.load_embeddings(chunks, "billing", show_progress=False)
        elapsed = time.time() - start

        assert count == 500
        # Should complete in reasonable time (< 10 seconds)
        assert elapsed < 10.0

    def test_query_performance_under_load(self, vector_store, sample_embedded_chunks):
        """Test query performance with realistic data"""
        # Load data
        vector_store.load_embeddings(
            sample_embedded_chunks, "billing", show_progress=False
        )

        # Run multiple queries and measure performance
        query_times = []
        query_embedding = [0.15] * 1536

        for _ in range(10):
            results = vector_store.search(
                query="pricing and billing information",
                agent_domain="billing",
                n_results=5,
                query_embedding=query_embedding,
            )
            query_times.append(results["query_time_ms"])

        # All queries should be fast
        assert all(t < 200 for t in query_times)

        # Average should be well under limit
        avg_time = sum(query_times) / len(query_times)
        assert avg_time < 100  # Average should be under 100ms

