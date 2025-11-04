"""
Tests for Streaming Chat Endpoint

Tests SSE streaming, event types, and error handling.
"""

import json
import pytest
from fastapi.testclient import TestClient

from src.api.main import app


class TestChatEndpoint:
    """Test streaming chat endpoint."""
    
    def test_chat_endpoint_exists(self):
        """Test that /api/v1/chat endpoint is registered."""
        client = TestClient(app)
        
        # POST without data should return validation error, not 404
        response = client.post("/api/v1/chat", json={})
        assert response.status_code != 404
    
    def test_chat_request_validation(self):
        """Test that chat request validates input."""
        client = TestClient(app)
        
        # Missing message field
        response = client.post("/api/v1/chat", json={})
        assert response.status_code == 422
        
        # Empty message
        response = client.post("/api/v1/chat", json={"message": ""})
        assert response.status_code == 422
        
        # Message too long (> 2000 chars)
        response = client.post("/api/v1/chat", json={"message": "x" * 2001})
        assert response.status_code == 422
    
    def test_chat_streaming_response(self):
        """Test that chat endpoint returns SSE stream."""
        client = TestClient(app)
        
        response = client.post(
            "/api/v1/chat",
            json={"message": "What are your pricing plans?"},
        )
        
        # Should return 200 with event-stream content type
        assert response.status_code == 200
        assert "text/event-stream" in response.headers["content-type"]
    
    def test_chat_stream_events(self):
        """Test that stream contains routing, token, and complete events."""
        client = TestClient(app)
        
        with client.stream(
            "POST",
            "/api/v1/chat",
            json={"message": "What are your pricing plans?"},
        ) as response:
            events = []
            event_types = []
            
            # Collect all events
            for line in response.iter_lines():
                if line.startswith("data: "):
                    data = line[6:]  # Remove "data: " prefix
                    try:
                        event_data = json.loads(data)
                        events.append(event_data)
                        event_types.append(event_data.get("type"))
                    except json.JSONDecodeError:
                        pass
            
            # Verify event sequence
            assert len(events) > 0, "Should receive at least one event"
            assert "routing" in event_types, "Should receive routing event"
            assert "token" in event_types, "Should receive token events"
            assert "complete" in event_types, "Should receive complete event"
            
            # Verify routing event comes first
            assert event_types[0] == "routing", "First event should be routing"
            
            # Verify complete event comes last
            assert event_types[-1] == "complete", "Last event should be complete"
    
    def test_chat_routing_event_structure(self):
        """Test that routing event has expected structure."""
        client = TestClient(app)
        
        with client.stream(
            "POST",
            "/api/v1/chat",
            json={"message": "What are your pricing plans?"},
        ) as response:
            for line in response.iter_lines():
                if line.startswith("data: "):
                    data = line[6:]
                    try:
                        event = json.loads(data)
                        if event.get("type") == "routing":
                            # Verify routing event structure
                            assert "content" in event
                            assert "metadata" in event
                            assert "selected_agent" in event["metadata"]
                            assert "confidence" in event["metadata"]
                            assert "rationale" in event["metadata"]
                            return  # Test passed
                    except json.JSONDecodeError:
                        pass
        
        pytest.fail("No routing event found in stream")
    
    def test_chat_token_event_structure(self):
        """Test that token events have expected structure."""
        client = TestClient(app)
        
        with client.stream(
            "POST",
            "/api/v1/chat",
            json={"message": "Test query"},
        ) as response:
            token_found = False
            for line in response.iter_lines():
                if line.startswith("data: "):
                    data = line[6:]
                    try:
                        event = json.loads(data)
                        if event.get("type") == "token":
                            # Verify token event structure
                            assert "content" in event
                            assert "metadata" in event
                            assert isinstance(event["content"], str)
                            token_found = True
                            break
                    except json.JSONDecodeError:
                        pass
            
            assert token_found, "No token event found in stream"
    
    def test_chat_complete_event_structure(self):
        """Test that complete event has expected structure."""
        client = TestClient(app)
        
        with client.stream(
            "POST",
            "/api/v1/chat",
            json={"message": "Test query"},
        ) as response:
            events = []
            for line in response.iter_lines():
                if line.startswith("data: "):
                    data = line[6:]
                    try:
                        event = json.loads(data)
                        events.append(event)
                    except json.JSONDecodeError:
                        pass
            
            # Get last event (should be complete)
            complete_event = events[-1]
            assert complete_event["type"] == "complete"
            assert "metadata" in complete_event
            assert "session_id" in complete_event["metadata"]
            assert "agent" in complete_event["metadata"]
            assert "total_tokens" in complete_event["metadata"]
    
    def test_chat_generates_session_id(self):
        """Test that session ID is generated if not provided."""
        client = TestClient(app)
        
        with client.stream(
            "POST",
            "/api/v1/chat",
            json={"message": "Test query"},
        ) as response:
            for line in response.iter_lines():
                if line.startswith("data: "):
                    data = line[6:]
                    try:
                        event = json.loads(data)
                        if event.get("type") == "complete":
                            session_id = event["metadata"]["session_id"]
                            assert session_id is not None
                            assert len(session_id) > 0
                            return
                    except json.JSONDecodeError:
                        pass
    
    def test_chat_uses_provided_session_id(self):
        """Test that provided session ID is used."""
        client = TestClient(app)
        test_session_id = "test-session-12345"
        
        with client.stream(
            "POST",
            "/api/v1/chat",
            json={
                "message": "Test query",
                "session_id": test_session_id,
            },
        ) as response:
            for line in response.iter_lines():
                if line.startswith("data: "):
                    data = line[6:]
                    try:
                        event = json.loads(data)
                        if event.get("type") == "complete":
                            session_id = event["metadata"]["session_id"]
                            assert session_id == test_session_id
                            return
                    except json.JSONDecodeError:
                        pass


class TestChatModels:
    """Test Pydantic models for chat."""
    
    def test_chat_request_model(self):
        """Test ChatRequest model validation."""
        from src.api.models import ChatRequest
        
        # Valid request
        request = ChatRequest(message="Test message")
        assert request.message == "Test message"
        assert request.session_id is None
        
        # With session ID
        request = ChatRequest(
            message="Test message",
            session_id="test-session",
        )
        assert request.session_id == "test-session"
    
    def test_stream_event_models(self):
        """Test stream event models."""
        from src.api.models import (
            RoutingEvent,
            TokenEvent,
            CompleteEvent,
            ErrorEvent,
        )
        
        # Routing event
        routing = RoutingEvent(
            content="Routing...",
            metadata={"selected_agent": "billing"},
        )
        assert routing.type == "routing"
        
        # Token event
        token = TokenEvent(content="word ")
        assert token.type == "token"
        
        # Complete event
        complete = CompleteEvent(
            content="Done",
            metadata={"session_id": "test"},
        )
        assert complete.type == "complete"
        
        # Error event
        error = ErrorEvent(
            content="Error occurred",
            metadata={"error_code": "test_error"},
        )
        assert error.type == "error"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

