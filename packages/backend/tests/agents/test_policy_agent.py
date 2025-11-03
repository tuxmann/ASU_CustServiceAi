"""
Unit tests for the Policy & Compliance Agent (Pure CAG).

Tests verify:
- CAG strategy: no ChromaDB queries after initialization
- Document caching behavior
- Source citations in responses
- Session-based caching
- Response accuracy
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from pathlib import Path

from src.agents.policy_agent import (
    PolicyAgent,
    PolicyResponse,
    CachedDocument,
    create_policy_agent,
)
from src.ingestion.vector_store import VectorStore


# Sample policy questions
POLICY_QUESTIONS = [
    "What is your refund policy?",
    "How do you handle my personal data?",
    "Can I cancel my subscription anytime?",
    "What are the terms of service?",
    "Do you comply with GDPR?",
    "How long do you retain my data?",
]


@pytest.fixture
def mock_vector_store():
    """Create a mock VectorStore with policy documents."""
    mock_store = Mock(spec=VectorStore)
    mock_store.collection_prefix = "test_"
    
    # Mock collection stats
    mock_store.get_collection_stats.return_value = {"count": 4}
    
    # Mock collection with documents
    mock_collection = Mock()
    mock_collection.get.return_value = {
        "ids": ["doc1", "doc2", "doc3", "doc4"],
        "documents": [
            "Refund Policy: We offer 30-day money-back guarantee for first-time subscribers.",
            "Privacy Policy: We collect and process data according to GDPR regulations.",
            "Terms of Service: By using our service, you agree to these terms.",
            "Data Retention: We retain data for 7 years or as required by law.",
        ],
        "metadatas": [
            {"document_type": "refund-policy", "source_file": "refund-policy.md"},
            {"document_type": "privacy-policy", "source_file": "privacy-policy.md"},
            {"document_type": "terms-of-service", "source_file": "terms.md"},
            {"document_type": "data-retention-policy", "source_file": "retention.md"},
        ],
    }
    
    mock_client = Mock()
    mock_client.get_collection.return_value = mock_collection
    mock_store.client = mock_client
    
    return mock_store


@pytest.fixture
def mock_openai_key():
    """Mock OpenAI API key."""
    return "test-api-key"


class TestCachedDocument:
    """Test the CachedDocument dataclass."""
    
    def test_cached_document_creation(self):
        """Test creating a cached document."""
        doc = CachedDocument(
            document_id="doc1",
            content="Test policy content",
            metadata={"document_type": "refund-policy"},
            source="refund-policy.md",
        )
        
        assert doc.document_id == "doc1"
        assert doc.content == "Test policy content"
        assert doc.metadata["document_type"] == "refund-policy"
        assert doc.source == "refund-policy.md"
    
    def test_get_section_reference(self):
        """Test generating section references for citations."""
        doc = CachedDocument(
            document_id="doc1",
            content="Test content",
            metadata={"document_type": "refund-policy"},
            source="refund-policy.md",
        )
        
        ref = doc.get_section_reference()
        assert ref == "Refund Policy"
    
    def test_get_section_reference_multi_word(self):
        """Test section reference for multi-word document types."""
        doc = CachedDocument(
            document_id="doc1",
            content="Test content",
            metadata={"document_type": "data-retention-policy"},
            source="retention.md",
        )
        
        ref = doc.get_section_reference()
        assert ref == "Data Retention Policy"


class TestPolicyResponse:
    """Test the PolicyResponse dataclass."""
    
    def test_policy_response_creation(self):
        """Test creating a policy response."""
        response = PolicyResponse(
            answer="You can get a refund within 30 days",
            sources=["Refund Policy"],
            confidence=1.0,
            cached_docs_used=4,
        )
        
        assert response.answer == "You can get a refund within 30 days"
        assert response.sources == ["Refund Policy"]
        assert response.confidence == 1.0
        assert response.cached_docs_used == 4
    
    def test_policy_response_to_dict(self):
        """Test converting response to dictionary."""
        response = PolicyResponse(
            answer="Test answer",
            sources=["Source 1", "Source 2"],
            confidence=0.95,
            cached_docs_used=4,
        )
        
        result = response.to_dict()
        
        assert result["answer"] == "Test answer"
        assert result["sources"] == ["Source 1", "Source 2"]
        assert result["confidence"] == 0.95
        assert result["cached_docs_used"] == 4


class TestPolicyAgentInitialization:
    """Test Policy Agent initialization and caching."""
    
    @patch("src.agents.policy_agent.ChatOpenAI")
    def test_agent_initialization(self, mock_chat_openai, mock_vector_store, mock_openai_key):
        """Test that agent initializes and loads cache."""
        agent = PolicyAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
            model="gpt-3.5-turbo",
            session_id="test-session",
        )
        
        # Verify agent was initialized
        assert agent.session_id == "test-session"
        assert agent.model == "gpt-3.5-turbo"
        assert agent.cache_loaded is True
        assert len(agent.cached_documents) == 4
        
        # Verify vector store was queried during initialization
        mock_vector_store.get_collection_stats.assert_called_once_with("policy")
    
    @patch("src.agents.policy_agent.ChatOpenAI")
    def test_documents_cached_on_init(self, mock_chat_openai, mock_vector_store, mock_openai_key):
        """Test that documents are cached during initialization."""
        agent = PolicyAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        # Verify documents were cached
        assert len(agent.cached_documents) == 4
        assert all(isinstance(doc, CachedDocument) for doc in agent.cached_documents)
        
        # Verify document contents
        doc_types = [doc.metadata["document_type"] for doc in agent.cached_documents]
        assert "refund-policy" in doc_types
        assert "privacy-policy" in doc_types
    
    @patch("src.agents.policy_agent.ChatOpenAI")
    def test_factory_function(self, mock_chat_openai, mock_vector_store, mock_openai_key):
        """Test factory function creates agent."""
        agent = create_policy_agent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
            model="gpt-4",
            session_id="factory-session",
        )
        
        assert isinstance(agent, PolicyAgent)
        assert agent.session_id == "factory-session"
        assert agent.model == "gpt-4"


class TestCAGStrategy:
    """Test Pure CAG strategy: no retrieval after initialization."""
    
    @patch("src.agents.policy_agent.ChatOpenAI")
    def test_no_chromadb_queries_after_init(self, mock_chat_openai, mock_vector_store, mock_openai_key):
        """Test that no ChromaDB queries happen after initialization."""
        # Initialize agent (will query ChromaDB once)
        agent = PolicyAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        # Reset mock call counts
        mock_vector_store.reset_mock()
        
        # Mock chain response
        mock_chain = Mock()
        mock_chain.invoke.return_value = "According to the Refund Policy, you can get a refund within 30 days."
        agent.chain = mock_chain
        
        # Answer a question
        response = agent.answer_question("What is your refund policy?")
        
        # Verify NO ChromaDB calls were made
        mock_vector_store.search.assert_not_called()
        mock_vector_store.get_collection_stats.assert_not_called()
        mock_vector_store.client.get_collection.assert_not_called()
        
        # Verify response was generated
        assert response.answer is not None
        assert response.cached_docs_used == 4
    
    @patch("src.agents.policy_agent.ChatOpenAI")
    def test_multiple_queries_use_same_cache(self, mock_chat_openai, mock_vector_store, mock_openai_key):
        """Test that multiple queries use the same cached documents."""
        agent = PolicyAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        # Reset mock after initialization
        mock_vector_store.reset_mock()
        
        # Mock chain
        mock_chain = Mock()
        mock_chain.invoke.return_value = "Policy response"
        agent.chain = mock_chain
        
        # Make multiple queries
        for _ in range(5):
            agent.answer_question("Test question")
        
        # Verify NO ChromaDB calls after initialization
        assert mock_vector_store.search.call_count == 0
        assert mock_vector_store.get_collection_stats.call_count == 0
    
    @patch("src.agents.policy_agent.ChatOpenAI")
    def test_cache_persists_across_questions(self, mock_chat_openai, mock_vector_store, mock_openai_key):
        """Test that cache persists for the entire session."""
        agent = PolicyAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        initial_cache_size = len(agent.cached_documents)
        
        # Mock chain
        mock_chain = Mock()
        mock_chain.invoke.return_value = "Response"
        agent.chain = mock_chain
        
        # Answer multiple questions
        agent.answer_question("Question 1")
        agent.answer_question("Question 2")
        agent.answer_question("Question 3")
        
        # Verify cache size hasn't changed
        assert len(agent.cached_documents) == initial_cache_size
        assert agent.cache_loaded is True


class TestResponseGeneration:
    """Test response generation and LCEL chain."""
    
    @patch("src.agents.policy_agent.ChatOpenAI")
    def test_answer_question_returns_response(self, mock_chat_openai, mock_vector_store, mock_openai_key):
        """Test that answer_question returns a PolicyResponse."""
        agent = PolicyAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        # Mock the entire chain
        mock_chain = Mock()
        mock_chain.invoke.return_value = "According to the Refund Policy, refunds are available."
        agent.chain = mock_chain
        
        response = agent.answer_question("What is your refund policy?")
        
        assert isinstance(response, PolicyResponse)
        assert response.answer is not None
        assert isinstance(response.sources, list)
        assert response.confidence > 0
    
    @patch("src.agents.policy_agent.ChatOpenAI")
    def test_citations_extracted(self, mock_chat_openai, mock_vector_store, mock_openai_key):
        """Test that source citations are extracted from responses."""
        agent = PolicyAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        # Mock the entire chain with citation
        mock_chain = Mock()
        mock_chain.invoke.return_value = (
            "According to the Refund Policy, you can get a refund within 30 days. "
            "The Privacy Policy also mentions data protection."
        )
        agent.chain = mock_chain
        
        response = agent.answer_question("What is your refund policy?")
        
        # Verify sources were extracted
        assert "Refund Policy" in response.sources
        assert "Privacy Policy" in response.sources
    
    @patch("src.agents.policy_agent.ChatOpenAI")
    def test_context_includes_all_cached_docs(self, mock_chat_openai, mock_vector_store, mock_openai_key):
        """Test that context includes all cached documents."""
        agent = PolicyAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        context = agent._format_cached_context()
        
        # Verify all document types are in context
        assert "Refund Policy" in context
        assert "Privacy Policy" in context
        assert "Terms Of Service" in context
        assert "Data Retention Policy" in context
    
    @patch("src.agents.policy_agent.ChatOpenAI")
    def test_error_handling(self, mock_chat_openai, mock_vector_store, mock_openai_key):
        """Test error handling when LLM fails."""
        agent = PolicyAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        # Mock chain to raise exception
        mock_chain = Mock()
        mock_chain.invoke.side_effect = Exception("API Error")
        agent.chain = mock_chain
        
        response = agent.answer_question("Test question")
        
        # Verify error response
        assert response.confidence == 0.0
        assert "error" in response.answer.lower()


class TestCacheManagement:
    """Test cache management features."""
    
    @patch("src.agents.policy_agent.ChatOpenAI")
    def test_get_cache_info(self, mock_chat_openai, mock_vector_store, mock_openai_key):
        """Test getting cache information."""
        agent = PolicyAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
            session_id="test-session",
            model="gpt-4",
        )
        
        info = agent.get_cache_info()
        
        assert info["session_id"] == "test-session"
        assert info["cached_documents"] == 4
        assert info["cache_loaded"] is True
        assert info["model"] == "gpt-4"
        assert isinstance(info["document_types"], list)
    
    @patch("src.agents.policy_agent.ChatOpenAI")
    def test_refresh_cache(self, mock_chat_openai, mock_vector_store, mock_openai_key):
        """Test refreshing the document cache."""
        agent = PolicyAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        initial_cache_size = len(agent.cached_documents)
        
        # Refresh cache
        agent.refresh_cache()
        
        # Verify cache was reloaded
        assert agent.cache_loaded is True
        assert len(agent.cached_documents) == initial_cache_size
    
    @patch("src.agents.policy_agent.ChatOpenAI")
    def test_cached_docs_used_in_response(self, mock_chat_openai, mock_vector_store, mock_openai_key):
        """Test that response includes count of cached docs used."""
        agent = PolicyAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        # Mock chain
        mock_chain = Mock()
        mock_chain.invoke.return_value = "Test response"
        agent.chain = mock_chain
        
        response = agent.answer_question("Test question")
        
        assert response.cached_docs_used == 4


class TestIntegration:
    """Integration tests with real ChromaDB (if available)."""
    
    @pytest.mark.skip(reason="Requires ChromaDB with actual data")
    def test_real_policy_question(self):
        """Test with real ChromaDB and OpenAI (integration test)."""
        from src.ingestion.vector_store import create_vector_store
        import os
        
        # This test requires actual ChromaDB and OpenAI API key
        vector_store = create_vector_store("./data/chroma_db")
        openai_key = os.getenv("OPENAI_API_KEY")
        
        if not openai_key:
            pytest.skip("OpenAI API key not available")
        
        agent = create_policy_agent(
            vector_store=vector_store,
            openai_api_key=openai_key,
        )
        
        response = agent.answer_question("What is your refund policy?")
        
        assert response.answer is not None
        assert len(response.sources) > 0
        assert response.confidence > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

