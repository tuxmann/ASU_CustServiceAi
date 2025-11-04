"""
Tests for Analytics Endpoints

Tests routing analytics API endpoints.
"""

import pytest
import tempfile
import json
from fastapi.testclient import TestClient

from src.api.main import app
from src.api.analytics import set_routing_analytics
from src.api.chat import set_routing_analytics as set_chat_analytics
from src.logging.analytics import RoutingAnalytics


@pytest.fixture
def test_routing_analytics():
    """Create a temporary routing analytics for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        analytics = RoutingAnalytics(log_dir=tmpdir)
        set_routing_analytics(analytics)
        set_chat_analytics(analytics)  # Also set for chat endpoint
        yield analytics


class TestAnalyticsEndpoint:
    """Test GET /api/v1/analytics/routing endpoint."""
    
    def test_get_routing_statistics_empty(self, test_routing_analytics):
        """Test getting statistics when no events logged."""
        client = TestClient(app)
        
        response = client.get("/api/v1/analytics/routing")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_queries"] == 0
        assert data["queries_by_agent"] == {}
        assert data["average_confidence"] == {}
        assert data["average_response_time_ms"] == 0.0
    
    def test_get_routing_statistics_with_data(self, test_routing_analytics):
        """Test getting statistics with logged events."""
        client = TestClient(app)
        
        # Log some events
        test_routing_analytics.log_routing_event(
            session_id="s1",
            user_query="Pricing question",
            selected_agent="billing",
            confidence=0.95,
            routing_rationale="Pricing related",
            response_time_ms=1000.0,
        )
        test_routing_analytics.log_routing_event(
            session_id="s2",
            user_query="API issue",
            selected_agent="technical",
            confidence=0.88,
            routing_rationale="Technical support",
            response_time_ms=1500.0,
        )
        
        response = client.get("/api/v1/analytics/routing")
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_queries"] == 2
        assert data["queries_by_agent"]["billing"] == 1
        assert data["queries_by_agent"]["technical"] == 1
        assert data["average_confidence"]["billing"] == 0.95
        assert data["average_confidence"]["technical"] == 0.88
        assert data["average_response_time_ms"] == 1250.0
    
    def test_get_routing_statistics_with_days_parameter(self, test_routing_analytics):
        """Test getting statistics with days parameter."""
        client = TestClient(app)
        
        # Log event
        test_routing_analytics.log_routing_event(
            session_id="s1",
            user_query="Test",
            selected_agent="policy",
            confidence=0.90,
            routing_rationale="Test",
        )
        
        # Request with custom days parameter
        response = client.get("/api/v1/analytics/routing?days=30")
        
        assert response.status_code == 200
        data = response.json()
        assert "date_range" in data


class TestAnalyticsIntegrationWithChat:
    """Test analytics integration with chat endpoint."""
    
    def test_chat_logs_routing_event(self, test_routing_analytics):
        """Test that chat endpoint logs routing events."""
        client = TestClient(app)
        
        # Send chat message
        with client.stream(
            "POST",
            "/api/v1/chat",
            json={"message": "What are your pricing plans?"},
        ) as response:
            # Consume stream
            for line in response.iter_lines():
                pass
        
        # Check that routing event was logged
        stats = test_routing_analytics.get_routing_statistics()
        assert stats["total_queries"] == 1
        assert "technical" in stats["queries_by_agent"]
    
    def test_chat_logs_multiple_events(self, test_routing_analytics):
        """Test that multiple chat requests log multiple events."""
        client = TestClient(app)
        
        # Send multiple messages
        messages = [
            "Pricing question",
            "Technical support",
            "Policy inquiry",
        ]
        
        for msg in messages:
            with client.stream(
                "POST",
                "/api/v1/chat",
                json={"message": msg},
            ) as response:
                for line in response.iter_lines():
                    pass
        
        # Verify all events logged
        stats = test_routing_analytics.get_routing_statistics()
        assert stats["total_queries"] == 3
    
    def test_chat_logs_response_time(self, test_routing_analytics):
        """Test that routing events include response time."""
        client = TestClient(app)
        
        # Send message
        with client.stream(
            "POST",
            "/api/v1/chat",
            json={"message": "Test query"},
        ) as response:
            for line in response.iter_lines():
                pass
        
        # Get recent events
        events = test_routing_analytics.get_recent_events(limit=1)
        assert len(events) == 1
        assert "response_time_ms" in events[0]
        assert events[0]["response_time_ms"] > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

