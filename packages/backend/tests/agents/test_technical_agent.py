"""
Unit tests for the Technical Support Agent (Pure RAG).

Tests verify:
- RAG strategy: ChromaDB queried for EVERY request
- Fresh retrieval (no caching)
- Document retrieval and ranking
- Source citations
- Response accuracy
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path

from src.agents.technical_agent import (
    TechnicalAgent,
    TechnicalResponse,
    RetrievedDocument,
    create_technical_agent,
)
from src.ingestion.vector_store import VectorStore


# Sample technical questions
TECHNICAL_QUESTIONS = [
    "How do I authenticate with the API?",
    "My webhook integration is not working",
    "I'm getting a 500 error",
    "What is the rate limit?",
    "How do I set up the Python SDK?",
    "The connection keeps timing out",
]


@pytest.fixture
def mock_vector_store():
    """Create a mock VectorStore for technical documents."""
    mock_store = Mock(spec=VectorStore)
    
    # Mock search results
    def mock_search(query, agent_domain, n_results, query_embedding):
        return {
            "query": query,
            "agent_domain": agent_domain,
            "n_results": n_results,
            "query_time_ms": 50.0,
            "results": [
                {
                    "id": "doc1",
                    "document": "API Authentication: Use Bearer token in Authorization header.",
                    "metadata": {"document_type": "api-authentication", "source_file": "api-auth.md"},
                    "distance": 0.2,
                },
                {
                    "id": "doc2",
                    "document": "Rate limits: 100 requests per minute for standard tier.",
                    "metadata": {"document_type": "rate-limits", "source_file": "limits.md"},
                    "distance": 0.5,
                },
                {
                    "id": "doc3",
                    "document": "SDK Setup: Install via pip install platform-sdk",
                    "metadata": {"document_type": "sdk-setup", "source_file": "sdk.md"},
                    "distance": 0.7,
                },
            ],
        }
    
    mock_store.search = Mock(side_effect=mock_search)
    return mock_store


@pytest.fixture
def mock_embedding_generator():
    """Mock EmbeddingGenerator."""
    with patch("src.agents.technical_agent.EmbeddingGenerator") as mock_gen:
        instance = Mock()
        instance.generate_embedding_for_query.return_value = [0.1] * 1536
        mock_gen.return_value = instance
        yield mock_gen


@pytest.fixture
def mock_openai_key():
    """Mock OpenAI API key."""
    return "test-api-key"


class TestRetrievedDocument:
    """Test the RetrievedDocument dataclass."""
    
    def test_retrieved_document_creation(self):
        """Test creating a retrieved document."""
        doc = RetrievedDocument(
            document_id="doc1",
            content="Test content",
            metadata={"document_type": "api-authentication"},
            distance=0.3,
        )
        
        assert doc.document_id == "doc1"
        assert doc.content == "Test content"
        assert doc.distance == 0.3
        assert doc.score > 0  # Score calculated from distance
    
    def test_score_calculation(self):
        """Test that score is calculated correctly from distance."""
        doc1 = RetrievedDocument(
            document_id="doc1",
            content="Test",
            metadata={},
            distance=0.0,  # Perfect match
        )
        doc2 = RetrievedDocument(
            document_id="doc2",
            content="Test",
            metadata={},
            distance=1.0,  # Less similar
        )
        
        # Lower distance should give higher score
        assert doc1.score > doc2.score
    
    def test_get_source_reference(self):
        """Test generating source references."""
        doc = RetrievedDocument(
            document_id="doc1",
            content="Test",
            metadata={"document_type": "api-authentication"},
            distance=0.2,
        )
        
        ref = doc.get_source_reference()
        assert "Api Authentication" in ref or "API" in ref.upper()
        assert "Guide" in ref


class TestTechnicalResponse:
    """Test the TechnicalResponse dataclass."""
    
    def test_technical_response_creation(self):
        """Test creating a technical response."""
        response = TechnicalResponse(
            answer="Use Bearer token authentication",
            sources=["API Authentication Guide"],
            retrieved_count=3,
            confidence=0.85,
            query_time_ms=45.2,
        )
        
        assert response.answer == "Use Bearer token authentication"
        assert response.sources == ["API Authentication Guide"]
        assert response.retrieved_count == 3
        assert response.confidence == 0.85
        assert response.query_time_ms == 45.2
    
    def test_technical_response_to_dict(self):
        """Test converting response to dictionary."""
        response = TechnicalResponse(
            answer="Test answer",
            sources=["Source 1"],
            retrieved_count=5,
            confidence=0.9,
            query_time_ms=50.0,
        )
        
        result = response.to_dict()
        
        assert result["answer"] == "Test answer"
        assert result["sources"] == ["Source 1"]
        assert result["retrieved_count"] == 5
        assert result["confidence"] == 0.9
        assert result["query_time_ms"] == 50.0


class TestTechnicalAgentInitialization:
    """Test Technical Agent initialization."""
    
    @patch("src.agents.technical_agent.ChatOpenAI")
    def test_agent_initialization(self, mock_chat_openai, mock_vector_store, mock_embedding_generator, mock_openai_key):
        """Test that agent initializes correctly."""
        agent = TechnicalAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
            model="gpt-3.5-turbo",
            top_k=5,
        )
        
        assert agent.model == "gpt-3.5-turbo"
        assert agent.top_k == 5
        assert agent.vector_store == mock_vector_store
    
    @patch("src.agents.technical_agent.ChatOpenAI")
    def test_factory_function(self, mock_chat_openai, mock_vector_store, mock_embedding_generator, mock_openai_key):
        """Test factory function creates agent."""
        agent = create_technical_agent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
            model="gpt-4",
            top_k=3,
        )
        
        assert isinstance(agent, TechnicalAgent)
        assert agent.model == "gpt-4"
        assert agent.top_k == 3


class TestRAGStrategy:
    """Test Pure RAG strategy: query ChromaDB for EVERY request."""
    
    @patch("src.agents.technical_agent.ChatOpenAI")
    def test_chromadb_queried_every_request(self, mock_chat_openai, mock_vector_store, mock_embedding_generator, mock_openai_key):
        """Test that ChromaDB is queried for EVERY request (Pure RAG)."""
        agent = TechnicalAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        # Mock chain
        mock_chain = Mock()
        mock_chain.invoke.return_value = "API authentication answer"
        agent.chain = mock_chain
        
        # Make multiple queries
        for i in range(5):
            agent.answer_question(f"Question {i}")
        
        # Verify ChromaDB was queried 5 times (once per request)
        assert mock_vector_store.search.call_count == 5
    
    @patch("src.agents.technical_agent.ChatOpenAI")
    def test_no_caching_between_queries(self, mock_chat_openai, mock_vector_store, mock_embedding_generator, mock_openai_key):
        """Test that no caching occurs between queries."""
        agent = TechnicalAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        # Mock chain
        mock_chain = Mock()
        mock_chain.invoke.return_value = "Answer"
        agent.chain = mock_chain
        
        # Ask same question twice
        agent.answer_question("Same question")
        agent.answer_question("Same question")
        
        # Verify both queries hit the database
        assert mock_vector_store.search.call_count == 2
    
    @patch("src.agents.technical_agent.ChatOpenAI")
    def test_fresh_retrieval_per_query(self, mock_chat_openai, mock_vector_store, mock_embedding_generator, mock_openai_key):
        """Test that each query gets fresh retrieval."""
        agent = TechnicalAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        # Mock chain
        mock_chain = Mock()
        mock_chain.invoke.return_value = "Answer"
        agent.chain = mock_chain
        
        # Reset mock to track calls
        mock_vector_store.search.reset_mock()
        
        # Make 3 different queries
        agent.answer_question("Query 1")
        agent.answer_question("Query 2")
        agent.answer_question("Query 3")
        
        # Each should trigger retrieval
        assert mock_vector_store.search.call_count == 3


class TestDocumentRetrieval:
    """Test document retrieval functionality."""
    
    @patch("src.agents.technical_agent.ChatOpenAI")
    def test_retrieve_documents(self, mock_chat_openai, mock_vector_store, mock_embedding_generator, mock_openai_key):
        """Test document retrieval returns correct format."""
        agent = TechnicalAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
            top_k=3,
        )
        
        docs, query_time = agent._retrieve_documents("Test query")
        
        assert len(docs) == 3
        assert all(isinstance(doc, RetrievedDocument) for doc in docs)
        assert query_time > 0
    
    @patch("src.agents.technical_agent.ChatOpenAI")
    def test_top_k_parameter(self, mock_chat_openai, mock_vector_store, mock_embedding_generator, mock_openai_key):
        """Test that top_k parameter controls retrieval count."""
        agent = TechnicalAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
            top_k=5,
        )
        
        docs, _ = agent._retrieve_documents("Test query", top_k=3)
        
        # Verify search was called with correct n_results
        call_args = mock_vector_store.search.call_args
        assert call_args[1]["n_results"] == 3


class TestResponseGeneration:
    """Test response generation with RAG."""
    
    @patch("src.agents.technical_agent.ChatOpenAI")
    def test_answer_question_returns_response(self, mock_chat_openai, mock_vector_store, mock_embedding_generator, mock_openai_key):
        """Test that answer_question returns TechnicalResponse."""
        agent = TechnicalAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        # Mock chain
        mock_chain = Mock()
        mock_chain.invoke.return_value = "Based on the API Authentication Guide, use Bearer tokens."
        agent.chain = mock_chain
        
        response = agent.answer_question("How do I authenticate?")
        
        assert isinstance(response, TechnicalResponse)
        assert response.answer is not None
        assert response.retrieved_count > 0
        assert response.query_time_ms > 0
    
    @patch("src.agents.technical_agent.ChatOpenAI")
    def test_citations_from_retrieved_docs(self, mock_chat_openai, mock_vector_store, mock_embedding_generator, mock_openai_key):
        """Test that sources are extracted from retrieved docs."""
        agent = TechnicalAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        # Mock chain with citation
        mock_chain = Mock()
        mock_chain.invoke.return_value = "According to the Api Authentication Guide, use Bearer tokens."
        agent.chain = mock_chain
        
        response = agent.answer_question("How to authenticate?")
        
        # Verify sources were extracted
        assert len(response.sources) > 0
    
    @patch("src.agents.technical_agent.ChatOpenAI")
    def test_confidence_calculation(self, mock_chat_openai, mock_vector_store, mock_embedding_generator, mock_openai_key):
        """Test that confidence is calculated from retrieval scores."""
        agent = TechnicalAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        # Mock chain
        mock_chain = Mock()
        mock_chain.invoke.return_value = "Answer"
        agent.chain = mock_chain
        
        response = agent.answer_question("Test question")
        
        # Confidence should be between 0 and 1
        assert 0.0 <= response.confidence <= 1.0
    
    @patch("src.agents.technical_agent.ChatOpenAI")
    def test_no_results_handling(self, mock_chat_openai, mock_embedding_generator, mock_openai_key):
        """Test handling when no documents are retrieved."""
        # Mock vector store with no results
        mock_store = Mock(spec=VectorStore)
        mock_store.search.return_value = {
            "query": "test",
            "agent_domain": "technical",
            "n_results": 0,
            "results": [],
        }
        
        agent = TechnicalAgent(
            vector_store=mock_store,
            openai_api_key=mock_openai_key,
        )
        
        response = agent.answer_question("Test question")
        
        # Should return graceful message
        assert response.retrieved_count == 0
        assert response.confidence == 0.0
        assert "couldn't find" in response.answer.lower() or "no" in response.answer.lower()


class TestContextFormatting:
    """Test context formatting from retrieved documents."""
    
    @patch("src.agents.technical_agent.ChatOpenAI")
    def test_format_retrieved_context(self, mock_chat_openai, mock_vector_store, mock_embedding_generator, mock_openai_key):
        """Test that context is formatted correctly."""
        agent = TechnicalAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        docs = [
            RetrievedDocument(
                document_id="doc1",
                content="Content 1",
                metadata={"document_type": "api-auth"},
                distance=0.2,
            ),
            RetrievedDocument(
                document_id="doc2",
                content="Content 2",
                metadata={"document_type": "sdk-setup"},
                distance=0.5,
            ),
        ]
        
        context = agent._format_retrieved_context(docs)
        
        # Verify both documents are in context
        assert "Content 1" in context
        assert "Content 2" in context
        assert "Document 1" in context
        assert "Document 2" in context


class TestAgentInfo:
    """Test agent information retrieval."""
    
    @patch("src.agents.technical_agent.ChatOpenAI")
    def test_get_agent_info(self, mock_chat_openai, mock_vector_store, mock_embedding_generator, mock_openai_key):
        """Test getting agent configuration info."""
        agent = TechnicalAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
            model="gpt-4",
            top_k=3,
        )
        
        info = agent.get_agent_info()
        
        assert info["agent_type"] == "technical_support"
        assert info["strategy"] == "pure_rag"
        assert info["model"] == "gpt-4"
        assert info["top_k"] == 3
        assert info["caching"] is False  # No caching in Pure RAG!


class TestIntegration:
    """Integration tests with real ChromaDB (if available)."""
    
    @pytest.mark.skip(reason="Requires ChromaDB with actual data")
    def test_real_technical_question(self):
        """Test with real ChromaDB and OpenAI (integration test)."""
        from src.ingestion.vector_store import create_vector_store
        import os
        
        vector_store = create_vector_store("./data/chroma_db")
        openai_key = os.getenv("OPENAI_API_KEY")
        
        if not openai_key:
            pytest.skip("OpenAI API key not available")
        
        agent = create_technical_agent(
            vector_store=vector_store,
            openai_api_key=openai_key,
        )
        
        response = agent.answer_question("How do I authenticate with the API?")
        
        assert response.answer is not None
        assert response.retrieved_count > 0
        assert len(response.sources) > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])


