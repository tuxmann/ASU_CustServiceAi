"""
Integration Tests for Customer Service AI

End-to-end tests verifying frontend and backend integration.

Prerequisites:
- Backend running on http://localhost:8000
- Frontend running on http://localhost:3000
- Environment variables configured
"""

import json
import pytest
import requests
import time
from typing import Generator

# Test configuration
BACKEND_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:3000"
API_BASE = f"{BACKEND_URL}/api/v1"


@pytest.fixture(scope="module")
def check_services_running():
    """
    Verify that both frontend and backend are running before tests.
    """
    try:
        backend_response = requests.get(f"{BACKEND_URL}/health", timeout=5)
        assert backend_response.status_code == 200, "Backend not responding"
        
        frontend_response = requests.get(FRONTEND_URL, timeout=5)
        assert frontend_response.status_code == 200, "Frontend not responding"
        
        print("\n✓ Backend and Frontend are both running")
        
    except requests.exceptions.ConnectionError as e:
        pytest.skip(f"Services not running: {e}")
    except requests.exceptions.Timeout:
        pytest.skip("Service timeout - make sure both services are running")


class TestBackendHealth:
    """Test backend health and basic endpoints."""
    
    def test_health_endpoint(self, check_services_running):
        """Test that backend health endpoint responds correctly."""
        response = requests.get(f"{BACKEND_URL}/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
        assert "version" in data
    
    def test_api_root(self, check_services_running):
        """Test that API root endpoint responds."""
        response = requests.get(f"{BACKEND_URL}/")
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
    
    def test_openapi_docs(self, check_services_running):
        """Test that OpenAPI documentation is accessible."""
        response = requests.get(f"{BACKEND_URL}/docs")
        
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]


class TestCORS:
    """Test CORS configuration."""
    
    def test_cors_preflight(self, check_services_running):
        """Test CORS preflight request from frontend origin."""
        response = requests.options(
            f"{API_BASE}/chat",
            headers={
                "Origin": FRONTEND_URL,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "Content-Type",
            }
        )
        
        assert response.status_code == 200
        assert "access-control-allow-origin" in response.headers
    
    def test_cors_actual_request(self, check_services_running):
        """Test actual request with CORS headers."""
        response = requests.get(
            f"{BACKEND_URL}/health",
            headers={"Origin": FRONTEND_URL}
        )
        
        assert response.status_code == 200
        # CORS headers should be present
        assert "access-control-allow-origin" in response.headers


class TestChatEndpoint:
    """Test chat streaming endpoint."""
    
    def test_chat_endpoint_exists(self, check_services_running):
        """Test that chat endpoint accepts POST requests."""
        response = requests.post(
            f"{API_BASE}/chat",
            json={"message": "Test"},
            headers={"Origin": FRONTEND_URL}
        )
        
        assert response.status_code == 200
        assert "text/event-stream" in response.headers["content-type"]
    
    def test_chat_streaming_response(self, check_services_running):
        """Test that chat returns SSE stream with correct events."""
        response = requests.post(
            f"{API_BASE}/chat",
            json={"message": "What are your pricing plans?"},
            stream=True,
            headers={"Origin": FRONTEND_URL}
        )
        
        assert response.status_code == 200
        
        events = []
        event_types = []
        
        # Read first few events
        for i, line in enumerate(response.iter_lines()):
            if i > 20:  # Limit to first 20 lines
                break
            
            if line:
                line_str = line.decode('utf-8')
                if line_str.startswith("data: "):
                    data_str = line_str[6:]
                    try:
                        event = json.loads(data_str)
                        events.append(event)
                        event_types.append(event.get("type"))
                    except json.JSONDecodeError:
                        pass
        
        # Verify we got events
        assert len(events) > 0, "Should receive at least one event"
        assert "routing" in event_types, "Should receive routing event"
        assert "token" in event_types, "Should receive token events"
        
        # Verify routing event structure
        routing_event = next(e for e in events if e["type"] == "routing")
        assert "content" in routing_event
        assert "metadata" in routing_event
        assert "selected_agent" in routing_event["metadata"]


class TestSessionManagement:
    """Test session persistence."""
    
    def test_create_session(self, check_services_running):
        """Test that chat creates a session."""
        # Send a message
        response = requests.post(
            f"{API_BASE}/chat",
            json={"message": "Hello"},
            stream=True
        )
        
        assert response.status_code == 200
        
        # Get session ID from complete event
        session_id = None
        for line in response.iter_lines():
            if line:
                line_str = line.decode('utf-8')
                if line_str.startswith("data: "):
                    try:
                        event = json.loads(line_str[6:])
                        if event["type"] == "complete":
                            session_id = event["metadata"].get("session_id")
                            break
                    except json.JSONDecodeError:
                        pass
        
        assert session_id is not None, "Should receive session ID"
        
        # Verify session exists
        session_response = requests.get(f"{API_BASE}/sessions/{session_id}")
        assert session_response.status_code == 200
        
        session_data = session_response.json()
        assert session_data["session_id"] == session_id
        assert len(session_data["conversation_history"]) == 2  # user + assistant
    
    def test_list_sessions(self, check_services_running):
        """Test listing all sessions."""
        response = requests.get(f"{API_BASE}/sessions")
        
        assert response.status_code == 200
        data = response.json()
        assert "sessions" in data
        assert "total" in data
        assert isinstance(data["sessions"], list)


class TestAnalyticsEndpoint:
    """Test analytics endpoint."""
    
    def test_get_routing_statistics(self, check_services_running):
        """Test retrieving routing statistics."""
        response = requests.get(f"{API_BASE}/analytics/routing")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "total_queries" in data
        assert "queries_by_agent" in data
        assert "average_confidence" in data
        assert "average_response_time_ms" in data
        assert "date_range" in data
    
    def test_analytics_with_days_parameter(self, check_services_running):
        """Test analytics with custom days parameter."""
        response = requests.get(f"{API_BASE}/analytics/routing?days=30")
        
        assert response.status_code == 200
        data = response.json()
        assert "total_queries" in data


class TestEndToEndFlow:
    """Test complete end-to-end user journeys."""
    
    def test_full_chat_flow(self, check_services_running):
        """Test complete chat flow from start to finish."""
        # Step 1: Send a message
        response = requests.post(
            f"{API_BASE}/chat",
            json={"message": "What are your pricing plans?"},
            stream=True
        )
        
        assert response.status_code == 200
        
        # Step 2: Collect stream events
        session_id = None
        agent = None
        response_content = ""
        
        for line in response.iter_lines():
            if line:
                line_str = line.decode('utf-8')
                if line_str.startswith("data: "):
                    try:
                        event = json.loads(line_str[6:])
                        
                        if event["type"] == "routing":
                            agent = event["metadata"].get("selected_agent")
                        elif event["type"] == "token":
                            response_content += event.get("content", "")
                        elif event["type"] == "complete":
                            session_id = event["metadata"].get("session_id")
                            break
                    except json.JSONDecodeError:
                        pass
        
        # Step 3: Verify we got all expected data
        assert agent is not None, "Should have routing decision"
        assert len(response_content) > 0, "Should have response content"
        assert session_id is not None, "Should have session ID"
        
        # Step 4: Verify session was persisted
        session_response = requests.get(f"{API_BASE}/sessions/{session_id}")
        assert session_response.status_code == 200
        
        # Step 5: Verify analytics was logged
        # Give it a moment to write to disk
        time.sleep(0.5)
        analytics_response = requests.get(f"{API_BASE}/analytics/routing")
        assert analytics_response.status_code == 200


class TestErrorHandling:
    """Test error handling and edge cases."""
    
    def test_invalid_chat_request(self, check_services_running):
        """Test chat with invalid request data."""
        response = requests.post(
            f"{API_BASE}/chat",
            json={}  # Missing message field
        )
        
        assert response.status_code == 422  # Validation error
    
    def test_nonexistent_session(self, check_services_running):
        """Test requesting non-existent session."""
        response = requests.get(f"{API_BASE}/sessions/nonexistent-id")
        
        assert response.status_code == 404
    
    def test_chat_with_empty_message(self, check_services_running):
        """Test chat with empty message."""
        response = requests.post(
            f"{API_BASE}/chat",
            json={"message": ""}
        )
        
        assert response.status_code == 422  # Validation error


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

