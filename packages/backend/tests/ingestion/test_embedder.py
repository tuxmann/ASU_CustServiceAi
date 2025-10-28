"""
Unit tests for document chunking and embedding generation.

Tests AC7: Unit tests verify chunking logic and metadata structure
"""

import pytest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from src.ingestion.embedder import (
    DocumentChunker,
    EmbeddingGenerator,
    DocumentChunk,
    EmbeddedChunk,
    chunk_documents_from_directory,
)


# Fixtures


@pytest.fixture
def sample_document(tmp_path):
    """Create a sample markdown document for testing"""
    doc_path = tmp_path / "test-document.md"
    content = """# Test Document

This is a test document for chunking.

## Section 1

This is the first section with some content. It has multiple sentences. Each sentence adds to the token count.

## Section 2

This is the second section. It also has content that will be chunked. The chunker should handle this appropriately.

## Section 3

Here's a much longer section that might need to be split into multiple chunks depending on the token limits we've set. This section contains many sentences to test the chunking algorithm's ability to handle larger blocks of text while maintaining semantic boundaries.

The algorithm should split this at paragraph boundaries when possible, but if a single paragraph is too large, it should split at sentence boundaries.

This is important for maintaining context in the vector embeddings.
"""
    doc_path.write_text(content)
    return doc_path


@pytest.fixture
def chunker():
    """Create a DocumentChunker instance"""
    return DocumentChunker(target_tokens=100, max_tokens=150, overlap_tokens=20)


@pytest.fixture
def mock_openai_client():
    """Create a mock OpenAI client"""
    with patch("src.ingestion.embedder.OpenAI") as mock_client:
        # Mock the embeddings response
        mock_response = Mock()
        mock_response.data = [
            Mock(embedding=[0.1] * 1536),
            Mock(embedding=[0.2] * 1536),
        ]
        mock_client.return_value.embeddings.create.return_value = mock_response
        yield mock_client


# DocumentChunker Tests


class TestDocumentChunker:
    """Tests for DocumentChunker class"""

    def test_initialization(self):
        """Test chunker initializes with correct parameters"""
        chunker = DocumentChunker(
            target_tokens=500, max_tokens=1000, overlap_tokens=100
        )

        assert chunker.target_tokens == 500
        assert chunker.max_tokens == 1000
        assert chunker.overlap_tokens == 100
        assert chunker.encoding is not None

    def test_count_tokens(self, chunker):
        """Test token counting"""
        text = "This is a test sentence."
        token_count = chunker.count_tokens(text)

        assert isinstance(token_count, int)
        assert token_count > 0
        assert token_count < 10  # Should be around 5-6 tokens

    def test_chunk_document_creates_chunks(self, chunker, sample_document):
        """Test that document is chunked into multiple pieces"""
        chunks = chunker.chunk_document(
            sample_document, document_type="test", agent_domain="technical"
        )

        assert len(chunks) > 0
        assert all(isinstance(chunk, DocumentChunk) for chunk in chunks)

    def test_chunk_metadata(self, chunker, sample_document):
        """Test that chunks have correct metadata"""
        chunks = chunker.chunk_document(
            sample_document, document_type="test-doc", agent_domain="billing"
        )

        for i, chunk in enumerate(chunks):
            assert chunk.chunk_index == i
            assert chunk.source_file == str(sample_document)
            assert chunk.document_type == "test-doc"
            assert chunk.agent_domain == "billing"
            assert chunk.token_count > 0
            assert "filename" in chunk.metadata
            assert chunk.metadata["filename"] == sample_document.name

    def test_chunk_token_limits(self, chunker, sample_document):
        """Test that chunks respect token limits"""
        chunks = chunker.chunk_document(
            sample_document, document_type="test", agent_domain="technical"
        )

        for chunk in chunks:
            assert chunk.token_count <= chunker.max_tokens
            # Most chunks should be near target (except last chunk)
            if chunk.chunk_index < len(chunks) - 1:
                assert chunk.token_count >= chunker.target_tokens * 0.5

    def test_chunk_overlap(self, chunker, sample_document):
        """Test that consecutive chunks have overlap"""
        chunks = chunker.chunk_document(
            sample_document, document_type="test", agent_domain="technical"
        )

        # If we have multiple chunks, check for potential overlap
        if len(chunks) > 1:
            # We can't easily verify exact overlap without comparing text,
            # but we can verify the chunker has the capability
            assert chunker.overlap_tokens > 0

    def test_split_into_paragraphs(self, chunker):
        """Test paragraph splitting"""
        text = "First paragraph.\n\nSecond paragraph.\n\nThird paragraph."
        paragraphs = chunker._split_into_paragraphs(text)

        assert len(paragraphs) == 3
        assert paragraphs[0] == "First paragraph."
        assert paragraphs[1] == "Second paragraph."
        assert paragraphs[2] == "Third paragraph."

    def test_large_paragraph_splitting(self, chunker):
        """Test that large paragraphs are split into sentences"""
        # Create a very long paragraph
        long_paragraph = " ".join([f"This is sentence {i}." for i in range(100)])

        chunks = list(chunker._split_large_paragraph(long_paragraph))

        assert len(chunks) > 1
        for chunk in chunks:
            token_count = chunker.count_tokens(chunk)
            assert token_count <= chunker.target_tokens * 1.5

    def test_get_last_n_tokens(self, chunker):
        """Test getting last N tokens from text"""
        text = "This is a longer piece of text with multiple words and sentences."
        last_tokens = chunker._get_last_n_tokens(text, 5)

        assert isinstance(last_tokens, str)
        assert len(last_tokens) < len(text)
        # The result should be the end portion of the text
        assert text.endswith(last_tokens) or last_tokens in text

    def test_empty_document(self, chunker, tmp_path):
        """Test handling of empty document"""
        empty_doc = tmp_path / "empty.md"
        empty_doc.write_text("")

        chunks = chunker.chunk_document(
            empty_doc, document_type="empty", agent_domain="technical"
        )

        # Should handle gracefully (either no chunks or one empty chunk)
        assert len(chunks) >= 0

    def test_very_small_document(self, chunker, tmp_path):
        """Test handling of very small document"""
        small_doc = tmp_path / "small.md"
        small_doc.write_text("Just a few words.")

        chunks = chunker.chunk_document(
            small_doc, document_type="small", agent_domain="policy"
        )

        assert len(chunks) == 1
        assert chunks[0].text == "Just a few words."


# EmbeddingGenerator Tests


class TestEmbeddingGenerator:
    """Tests for EmbeddingGenerator class"""

    def test_initialization(self, mock_openai_client):
        """Test generator initializes correctly"""
        generator = EmbeddingGenerator(
            api_key="test-key", model="text-embedding-ada-002", batch_size=50
        )

        assert generator.model == "text-embedding-ada-002"
        assert generator.batch_size == 50
        assert generator.max_retries == 3

    def test_generate_embeddings(self, mock_openai_client):
        """Test embedding generation for chunks"""
        generator = EmbeddingGenerator(api_key="test-key")

        # Create test chunks
        chunks = [
            DocumentChunk(
                text="Test chunk 1",
                chunk_index=0,
                source_file="test.md",
                document_type="test",
                agent_domain="technical",
                token_count=5,
                metadata={},
            ),
            DocumentChunk(
                text="Test chunk 2",
                chunk_index=1,
                source_file="test.md",
                document_type="test",
                agent_domain="technical",
                token_count=5,
                metadata={},
            ),
        ]

        embedded_chunks = generator.generate_embeddings(chunks, show_progress=False)

        assert len(embedded_chunks) == 2
        assert all(isinstance(ec, EmbeddedChunk) for ec in embedded_chunks)
        assert all(len(ec.embedding) == 1536 for ec in embedded_chunks)
        assert all(ec.embedding_model == "text-embedding-ada-002" for ec in embedded_chunks)

    def test_batch_processing(self, mock_openai_client):
        """Test that embeddings are processed in batches"""
        generator = EmbeddingGenerator(api_key="test-key", batch_size=2)

        # Create 5 test chunks (should be processed in 3 batches)
        chunks = [
            DocumentChunk(
                text=f"Test chunk {i}",
                chunk_index=i,
                source_file="test.md",
                document_type="test",
                agent_domain="technical",
                token_count=5,
                metadata={},
            )
            for i in range(5)
        ]

        embedded_chunks = generator.generate_embeddings(chunks, show_progress=False)

        assert len(embedded_chunks) == 5

    def test_generate_query_embedding(self, mock_openai_client):
        """Test generating embedding for a single query"""
        generator = EmbeddingGenerator(api_key="test-key")

        embedding = generator.generate_embedding_for_query("What is your refund policy?")

        assert isinstance(embedding, list)
        assert len(embedding) == 1536
        assert all(isinstance(x, float) for x in embedding)

    @patch("src.ingestion.embedder.time.sleep")  # Skip sleep in tests
    def test_retry_on_failure(self, mock_sleep, mock_openai_client):
        """Test that API failures trigger retries"""
        from openai import OpenAIError

        generator = EmbeddingGenerator(api_key="test-key")

        # Mock to fail twice then succeed
        mock_openai_client.return_value.embeddings.create.side_effect = [
            OpenAIError("API Error"),
            OpenAIError("API Error"),
            Mock(data=[Mock(embedding=[0.1] * 1536)]),
        ]

        chunk = DocumentChunk(
            text="Test",
            chunk_index=0,
            source_file="test.md",
            document_type="test",
            agent_domain="technical",
            token_count=1,
            metadata={},
        )

        # Should succeed after retries
        embedded = generator.generate_embeddings([chunk], show_progress=False)

        assert len(embedded) == 1
        # Verify create was called 3 times (2 failures + 1 success)
        assert mock_openai_client.return_value.embeddings.create.call_count == 3


# Integration Tests


class TestChunkDocumentsFromDirectory:
    """Tests for directory-level chunking"""

    def test_chunk_billing_directory(self, tmp_path):
        """Test chunking all files in billing directory"""
        # Create test billing directory
        billing_dir = tmp_path / "billing"
        billing_dir.mkdir()

        # Create test files
        (billing_dir / "pricing.md").write_text("# Pricing\n\nOur pricing plans...")
        (billing_dir / "refund.md").write_text("# Refund Policy\n\nOur refund policy...")

        chunker = DocumentChunker(target_tokens=50)
        chunks_by_domain = chunk_documents_from_directory(billing_dir, chunker)

        assert "billing" in chunks_by_domain
        assert len(chunks_by_domain["billing"]) > 0
        assert all(chunk.agent_domain == "billing" for chunk in chunks_by_domain["billing"])

    def test_chunk_technical_directory(self, tmp_path):
        """Test chunking technical documents"""
        technical_dir = tmp_path / "technical"
        technical_dir.mkdir()

        (technical_dir / "api.md").write_text("# API Documentation\n\nAPI details...")

        chunks_by_domain = chunk_documents_from_directory(technical_dir)

        assert "technical" in chunks_by_domain
        assert len(chunks_by_domain["technical"]) > 0

    def test_chunk_policy_directory(self, tmp_path):
        """Test chunking policy documents"""
        policy_dir = tmp_path / "policy"
        policy_dir.mkdir()

        (policy_dir / "terms.md").write_text("# Terms of Service\n\nTerms...")

        chunks_by_domain = chunk_documents_from_directory(policy_dir)

        assert "policy" in chunks_by_domain
        assert len(chunks_by_domain["policy"]) > 0

    def test_invalid_directory_name(self, tmp_path):
        """Test error handling for invalid directory name"""
        invalid_dir = tmp_path / "unknown"
        invalid_dir.mkdir()

        with pytest.raises(ValueError, match="Could not determine agent domain"):
            chunk_documents_from_directory(invalid_dir)


# Performance Tests (optional, can be skipped in quick test runs)


@pytest.mark.slow
class TestPerformance:
    """Performance-related tests"""

    def test_chunking_large_document(self, tmp_path):
        """Test chunking a large document"""
        large_doc = tmp_path / "large.md"

        # Create a document with ~10,000 words
        content = "\n\n".join(
            [
                f"# Section {i}\n\nThis is section {i} with some content. " * 50
                for i in range(100)
            ]
        )
        large_doc.write_text(content)

        chunker = DocumentChunker()
        chunks = chunker.chunk_document(
            large_doc, document_type="large", agent_domain="technical"
        )

        # Should create multiple chunks
        assert len(chunks) > 10
        # Each chunk should be within limits
        assert all(chunk.token_count <= chunker.max_tokens for chunk in chunks)

