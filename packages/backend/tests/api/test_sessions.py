"""
Tests for Session Management Endpoints

Tests session retrieval and management endpoints.
"""

import pytest
import tempfile
from fastapi.testclient import TestClient

from src.api.main import app
from src.api.sessions import set_session_store
from src.storage.session_store import SessionStore


@pytest.fixture
def test_session_store():
    """Create a temporary session store for testing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        store = SessionStore(storage_dir=tmpdir)
        set_session_store(store)
        yield store


class TestSessionListEndpoint:
    """Test GET /api/v1/sessions endpoint."""
    
    def test_list_sessions_empty(self, test_session_store):
        """Test listing sessions when none exist."""
        client = TestClient(app)
        
        response = client.get("/api/v1/sessions")
        
        assert response.status_code == 200
        data = response.json()
        assert "sessions" in data
        assert "total" in data
        assert data["sessions"] == []
        assert data["total"] == 0
    
    def test_list_sessions_with_data(self, test_session_store):
        """Test listing sessions with existing data."""
        client = TestClient(app)
        
        # Create test sessions
        test_session_store.create_session(session_id="session-1")
        test_session_store.create_session(session_id="session-2")
        
        response = client.get("/api/v1/sessions")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["sessions"]) == 2
        assert data["total"] == 2
        
        # Verify session structure
        session = data["sessions"][0]
        assert "session_id" in session
        assert "created_at" in session
        assert "updated_at" in session
        assert "message_count" in session


class TestSessionDetailEndpoint:
    """Test GET /api/v1/sessions/{session_id} endpoint."""
    
    def test_get_existing_session(self, test_session_store):
        """Test retrieving an existing session."""
        client = TestClient(app)
        
        # Create test session
        session_data = test_session_store.create_session(session_id="test-session")
        
        response = client.get("/api/v1/sessions/test-session")
        
        assert response.status_code == 200
        data = response.json()
        assert data["session_id"] == "test-session"
        assert "created_at" in data
        assert "updated_at" in data
        assert "conversation_history" in data
        assert "agent_cache_state" in data
    
    def test_get_non_existing_session(self, test_session_store):
        """Test retrieving non-existing session returns 404."""
        client = TestClient(app)
        
        response = client.get("/api/v1/sessions/non-existent")
        
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
    
    def test_get_session_with_conversation_history(self, test_session_store):
        """Test retrieving session with conversation history."""
        client = TestClient(app)
        
        # Create session with messages
        test_session_store.update_conversation_history(
            session_id="chat-session",
            user_message="Hello",
            assistant_response="Hi!",
            metadata={"agent": "technical"},
        )
        
        response = client.get("/api/v1/sessions/chat-session")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data["conversation_history"]) == 2
        
        user_msg = data["conversation_history"][0]
        assert user_msg["role"] == "user"
        assert user_msg["content"] == "Hello"
        
        assistant_msg = data["conversation_history"][1]
        assert assistant_msg["role"] == "assistant"
        assert assistant_msg["content"] == "Hi!"


class TestSessionDeleteEndpoint:
    """Test DELETE /api/v1/sessions/{session_id} endpoint."""
    
    def test_delete_existing_session(self, test_session_store):
        """Test deleting an existing session."""
        client = TestClient(app)
        
        # Create test session
        test_session_store.create_session(session_id="delete-me")
        
        response = client.delete("/api/v1/sessions/delete-me")
        
        assert response.status_code == 204
        
        # Verify session is deleted
        assert not test_session_store.session_exists("delete-me")
    
    def test_delete_non_existing_session(self, test_session_store):
        """Test deleting non-existing session returns 404."""
        client = TestClient(app)
        
        response = client.delete("/api/v1/sessions/non-existent")
        
        assert response.status_code == 404


class TestSessionIntegrationWithChat:
    """Test session integration with chat endpoint."""
    
    def test_chat_creates_and_persists_session(self, test_session_store):
        """Test that chat creates and persists session."""
        client = TestClient(app)
        
        # Send chat message with specific session ID
        session_id = "integration-test-session"
        
        with client.stream(
            "POST",
            "/api/v1/chat",
            json={"message": "Hello", "session_id": session_id},
        ) as response:
            # Consume stream
            for line in response.iter_lines():
                pass
        
        # Verify session was created and has conversation history
        session_data = test_session_store.load_session(session_id)
        assert session_data is not None
        assert len(session_data["conversation_history"]) == 2  # user + assistant
        
        user_msg = session_data["conversation_history"][0]
        assert user_msg["role"] == "user"
        assert user_msg["content"] == "Hello"
        
        assistant_msg = session_data["conversation_history"][1]
        assert assistant_msg["role"] == "assistant"
        assert len(assistant_msg["content"]) > 0
    
    def test_chat_retrieves_existing_session(self, test_session_store):
        """Test that chat retrieves and appends to existing session."""
        client = TestClient(app)
        
        session_id = "existing-session"
        
        # Pre-populate session with a message
        test_session_store.update_conversation_history(
            session_id=session_id,
            user_message="First message",
            assistant_response="First response",
        )
        
        # Send another message
        with client.stream(
            "POST",
            "/api/v1/chat",
            json={"message": "Second message", "session_id": session_id},
        ) as response:
            for line in response.iter_lines():
                pass
        
        # Verify session has both conversations
        session_data = test_session_store.load_session(session_id)
        assert len(session_data["conversation_history"]) == 4  # 2 exchanges
        
        # Verify messages are in order
        messages = session_data["conversation_history"]
        assert messages[0]["content"] == "First message"
        assert messages[1]["content"] == "First response"
        assert messages[2]["content"] == "Second message"
        assert len(messages[3]["content"]) > 0  # assistant response


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

