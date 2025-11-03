"""
Unit tests for the Billing Support Agent (Hybrid RAG/CAG).

Tests verify:
- Hybrid strategy: RAG on first call, CAG on subsequent calls
- Session caching behavior
- Cache management
- Response accuracy
"""

import pytest
from unittest.mock import Mock, patch

from src.agents.billing_agent import (
    BillingAgent,
    BillingResponse,
    SessionCache,
    create_billing_agent,
)
from src.ingestion.vector_store import VectorStore


@pytest.fixture
def mock_vector_store():
    """Mock VectorStore with billing documents."""
    mock_store = Mock(spec=VectorStore)
    
    def mock_search(query, agent_domain, n_results, query_embedding):
        return {
            "query": query,
            "agent_domain": agent_domain,
            "n_results": n_results,
            "results": [
                {"id": "b1", "document": "Pricing: $10/month for basic plan", 
                 "metadata": {"document_type": "pricing-plans"}, "distance": 0.1},
                {"id": "b2", "document": "Payment methods: credit card, PayPal",
                 "metadata": {"document_type": "payment-methods"}, "distance": 0.3},
                {"id": "b3", "document": "Invoices sent monthly via email",
                 "metadata": {"document_type": "invoice-guide"}, "distance": 0.5},
            ],
        }
    
    mock_store.search = Mock(side_effect=mock_search)
    return mock_store


@pytest.fixture
def mock_embedding_generator():
    """Mock EmbeddingGenerator."""
    with patch("src.agents.billing_agent.EmbeddingGenerator") as mock_gen:
        instance = Mock()
        instance.generate_embedding_for_query.return_value = [0.1] * 1536
        mock_gen.return_value = instance
        yield mock_gen


@pytest.fixture
def mock_openai_key():
    return "test-key"


class TestSessionCache:
    """Test SessionCache dataclass."""
    
    def test_cache_creation(self):
        cache = SessionCache()
        assert cache.is_empty()
        assert cache.query_count == 0
    
    def test_add_documents(self):
        cache = SessionCache()
        docs = [{"id": "1", "content": "test"}]
        cache.add_documents(docs)
        assert not cache.is_empty()
        assert len(cache.documents) == 1
    
    def test_increment_query_count(self):
        cache = SessionCache()
        cache.increment_query_count()
        cache.increment_query_count()
        assert cache.query_count == 2


class TestBillingResponse:
    """Test BillingResponse dataclass."""
    
    def test_response_creation(self):
        response = BillingResponse(
            answer="Test answer",
            sources=["Pricing Plans"],
            strategy_used="rag",
            from_cache=False,
            retrieved_count=3,
            confidence=0.9,
            query_time_ms=50.0,
        )
        
        assert response.strategy_used == "rag"
        assert not response.from_cache
    
    def test_response_to_dict(self):
        response = BillingResponse(answer="Test", strategy_used="cag", from_cache=True)
        result = response.to_dict()
        assert result["strategy_used"] == "cag"
        assert result["from_cache"] is True


class TestBillingAgentInitialization:
    """Test agent initialization."""
    
    @patch("src.agents.billing_agent.ChatOpenAI")
    def test_agent_initialization(self, mock_chat, mock_vector_store, mock_embedding_generator, mock_openai_key):
        agent = BillingAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
            session_id="test-session"
        )
        
        assert agent.session_id == "test-session"
        assert agent.session_cache.is_empty()
    
    @patch("src.agents.billing_agent.ChatOpenAI")
    def test_factory_function(self, mock_chat, mock_vector_store, mock_embedding_generator, mock_openai_key):
        agent = create_billing_agent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
            session_id="factory-session"
        )
        
        assert isinstance(agent, BillingAgent)
        assert agent.session_id == "factory-session"


class TestHybridStrategy:
    """Test Hybrid RAG/CAG strategy."""
    
    @patch("src.agents.billing_agent.ChatOpenAI")
    def test_first_query_uses_rag(self, mock_chat, mock_vector_store, mock_embedding_generator, mock_openai_key):
        """Test that first query uses RAG (retrieves from ChromaDB)."""
        agent = BillingAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        # Mock chain
        mock_chain = Mock()
        mock_chain.invoke.return_value = "Pricing answer"
        agent.chain = mock_chain
        
        # First query
        response = agent.answer_question("What are your prices?")
        
        # Verify RAG was used
        assert response.strategy_used == "rag"
        assert not response.from_cache
        assert mock_vector_store.search.call_count == 1
    
    @patch("src.agents.billing_agent.ChatOpenAI")
    def test_second_query_uses_cag(self, mock_chat, mock_vector_store, mock_embedding_generator, mock_openai_key):
        """Test that second query uses CAG (cached documents)."""
        agent = BillingAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        mock_chain = Mock()
        mock_chain.invoke.return_value = "Answer"
        agent.chain = mock_chain
        
        # First query (RAG)
        agent.answer_question("Question 1")
        
        # Reset mock to track second query
        mock_vector_store.search.reset_mock()
        
        # Second query (should use CAG)
        response = agent.answer_question("Question 2")
        
        # Verify CAG was used
        assert response.strategy_used == "cag"
        assert response.from_cache
        assert mock_vector_store.search.call_count == 0  # No DB query!
    
    @patch("src.agents.billing_agent.ChatOpenAI")
    def test_multiple_queries_use_same_cache(self, mock_chat, mock_vector_store, mock_embedding_generator, mock_openai_key):
        """Test that multiple queries use the same cache."""
        agent = BillingAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        mock_chain = Mock()
        mock_chain.invoke.return_value = "Answer"
        agent.chain = mock_chain
        
        # First query (RAG - triggers retrieval)
        agent.answer_question("Query 1")
        
        # Reset mock
        mock_vector_store.search.reset_mock()
        
        # Multiple subsequent queries (all CAG)
        for i in range(5):
            response = agent.answer_question(f"Query {i+2}")
            assert response.from_cache
        
        # Verify NO additional DB queries
        assert mock_vector_store.search.call_count == 0


class TestCacheManagement:
    """Test cache management features."""
    
    @patch("src.agents.billing_agent.ChatOpenAI")
    def test_clear_cache(self, mock_chat, mock_vector_store, mock_embedding_generator, mock_openai_key):
        """Test clearing the cache."""
        agent = BillingAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        mock_chain = Mock()
        mock_chain.invoke.return_value = "Answer"
        agent.chain = mock_chain
        
        # Query to populate cache
        agent.answer_question("Question")
        assert not agent.session_cache.is_empty()
        
        # Clear cache
        agent.clear_cache()
        assert agent.session_cache.is_empty()
    
    @patch("src.agents.billing_agent.ChatOpenAI")
    def test_force_retrieval(self, mock_chat, mock_vector_store, mock_embedding_generator, mock_openai_key):
        """Test forcing retrieval even with cache."""
        agent = BillingAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
        )
        
        mock_chain = Mock()
        mock_chain.invoke.return_value = "Answer"
        agent.chain = mock_chain
        
        # First query
        agent.answer_question("Query 1")
        
        # Reset mock
        mock_vector_store.search.reset_mock()
        
        # Force retrieval (should query DB even with cache)
        response = agent.answer_question("Query 2", force_retrieval=True)
        
        assert response.strategy_used == "rag"
        assert not response.from_cache
        assert mock_vector_store.search.call_count == 1
    
    @patch("src.agents.billing_agent.ChatOpenAI")
    def test_get_cache_info(self, mock_chat, mock_vector_store, mock_embedding_generator, mock_openai_key):
        """Test getting cache information."""
        agent = BillingAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
            session_id="test-session",
        )
        
        mock_chain = Mock()
        mock_chain.invoke.return_value = "Answer"
        agent.chain = mock_chain
        
        # Before query
        info = agent.get_cache_info()
        assert info["cache_status"] == "empty"
        
        # After query
        agent.answer_question("Query")
        info = agent.get_cache_info()
        assert info["cache_status"] == "active"
        assert info["session_id"] == "test-session"


class TestAgentInfo:
    """Test agent information."""
    
    @patch("src.agents.billing_agent.ChatOpenAI")
    def test_get_agent_info(self, mock_chat, mock_vector_store, mock_embedding_generator, mock_openai_key):
        """Test getting agent configuration."""
        agent = BillingAgent(
            vector_store=mock_vector_store,
            openai_api_key=mock_openai_key,
            model="gpt-4",
            top_k=3,
        )
        
        info = agent.get_agent_info()
        
        assert info["agent_type"] == "billing_support"
        assert info["strategy"] == "hybrid_rag_cag"
        assert info["model"] == "gpt-4"
        assert info["top_k"] == 3
        assert "cache_active" in info


class TestIntegration:
    """Integration tests."""
    
    @pytest.mark.skip(reason="Requires ChromaDB with actual data")
    def test_real_billing_question(self):
        """Integration test with real data."""
        from src.ingestion.vector_store import create_vector_store
        import os
        
        vector_store = create_vector_store("./data/chroma_db")
        openai_key = os.getenv("OPENAI_API_KEY")
        
        if not openai_key:
            pytest.skip("OpenAI API key not available")
        
        agent = create_billing_agent(
            vector_store=vector_store,
            openai_api_key=openai_key,
        )
        
        # First query (RAG)
        response1 = agent.answer_question("What are your pricing plans?")
        assert response1.strategy_used == "rag"
        
        # Second query (CAG)
        response2 = agent.answer_question("How do I upgrade?")
        assert response2.strategy_used == "cag"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
