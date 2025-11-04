"""
Tests for Session Storage

Unit tests for SessionStore CRUD operations.
"""

import json
import pytest
import tempfile
from pathlib import Path

from src.storage.session_store import SessionStore, create_session_store


class TestSessionStoreInitialization:
    """Test SessionStore initialization."""
    
    def test_session_store_creates_directory(self):
        """Test that SessionStore creates storage directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            storage_path = Path(tmpdir) / "sessions"
            store = SessionStore(storage_dir=str(storage_path))
            
            assert storage_path.exists()
            assert storage_path.is_dir()
    
    def test_create_session_store_factory(self):
        """Test factory function creates SessionStore."""
        with tempfile.TemporaryDirectory() as tmpdir:
            store = create_session_store(storage_dir=tmpdir)
            
            assert isinstance(store, SessionStore)
            assert store.storage_dir == Path(tmpdir)


class TestSessionCreation:
    """Test session creation."""
    
    def test_generate_session_id(self):
        """Test session ID generation."""
        with tempfile.TemporaryDirectory() as tmpdir:
            store = SessionStore(storage_dir=tmpdir)
            
            session_id = store.generate_session_id()
            
            assert session_id is not None
            assert isinstance(session_id, str)
            assert len(session_id) > 0
    
    def test_create_session_without_id(self):
        """Test creating session without providing ID."""
        with tempfile.TemporaryDirectory() as tmpdir:
            store = SessionStore(storage_dir=tmpdir)
            
            session_data = store.create_session()
            
            assert "session_id" in session_data
            assert "created_at" in session_data
            assert "updated_at" in session_data
            assert session_data["conversation_history"] == []
            assert session_data["agent_cache_state"] == {}
    
    def test_create_session_with_id(self):
        """Test creating session with specific ID."""
        with tempfile.TemporaryDirectory() as tmpdir:
            store = SessionStore(storage_dir=tmpdir)
            
            custom_id = "test-session-123"
            session_data = store.create_session(session_id=custom_id)
            
            assert session_data["session_id"] == custom_id
    
    def test_create_session_saves_to_disk(self):
        """Test that created session is saved to disk."""
        with tempfile.TemporaryDirectory() as tmpdir:
            store = SessionStore(storage_dir=tmpdir)
            
            session_data = store.create_session()
            session_id = session_data["session_id"]
            
            session_file = Path(tmpdir) / f"{session_id}.json"
            assert session_file.exists()


class TestSessionExistence:
    """Test checking session existence."""
    
    def test_session_exists_returns_true_for_existing(self):
        """Test that session_exists returns True for existing session."""
        with tempfile.TemporaryDirectory() as tmpdir:
            store = SessionStore(storage_dir=tmpdir)
            
            session_data = store.create_session()
            session_id = session_data["session_id"]
            
            assert store.session_exists(session_id) is True
    
    def test_session_exists_returns_false_for_non_existing(self):
        """Test that session_exists returns False for non-existing session."""
        with tempfile.TemporaryDirectory() as tmpdir:
            store = SessionStore(storage_dir=tmpdir)
            
            assert store.session_exists("non-existent-id") is False


class TestSessionLoad:
    """Test loading sessions."""
    
    def test_load_existing_session(self):
        """Test loading an existing session."""
        with tempfile.TemporaryDirectory() as tmpdir:
            store = SessionStore(storage_dir=tmpdir)
            
            # Create session
            created = store.create_session()
            session_id = created["session_id"]
            
            # Load session
            loaded = store.load_session(session_id)
            
            assert loaded is not None
            assert loaded["session_id"] == session_id
            assert loaded["created_at"] == created["created_at"]
    
    def test_load_non_existing_session(self):
        """Test loading non-existing session returns None."""
        with tempfile.TemporaryDirectory() as tmpdir:
            store = SessionStore(storage_dir=tmpdir)
            
            loaded = store.load_session("non-existent-id")
            
            assert loaded is None


class TestSessionSave:
    """Test saving sessions."""
    
    def test_save_session_updates_timestamp(self):
        """Test that saving updates the updated_at timestamp."""
        with tempfile.TemporaryDirectory() as tmpdir:
            store = SessionStore(storage_dir=tmpdir)
            
            # Create session
            session_data = store.create_session()
            session_id = session_data["session_id"]
            original_updated_at = session_data["updated_at"]
            
            # Save with changes
            session_data["conversation_history"].append({"test": "message"})
            success = store.save_session(session_id, session_data)
            
            assert success is True
            
            # Load and verify timestamp changed
            loaded = store.load_session(session_id)
            assert loaded["updated_at"] != original_updated_at


class TestConversationHistory:
    """Test conversation history management."""
    
    def test_update_conversation_history(self):
        """Test adding messages to conversation history."""
        with tempfile.TemporaryDirectory() as tmpdir:
            store = SessionStore(storage_dir=tmpdir)
            
            session_id = "test-session"
            
            success = store.update_conversation_history(
                session_id=session_id,
                user_message="Hello",
                assistant_response="Hi there!",
                metadata={"agent": "technical"},
            )
            
            assert success is True
            
            # Load and verify
            session_data = store.load_session(session_id)
            assert len(session_data["conversation_history"]) == 2
            
            user_msg = session_data["conversation_history"][0]
            assert user_msg["role"] == "user"
            assert user_msg["content"] == "Hello"
            
            assistant_msg = session_data["conversation_history"][1]
            assert assistant_msg["role"] == "assistant"
            assert assistant_msg["content"] == "Hi there!"
            assert assistant_msg["metadata"]["agent"] == "technical"
    
    def test_update_conversation_creates_session_if_not_exists(self):
        """Test that updating conversation creates session if it doesn't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            store = SessionStore(storage_dir=tmpdir)
            
            session_id = "new-session"
            
            success = store.update_conversation_history(
                session_id=session_id,
                user_message="Test",
                assistant_response="Response",
            )
            
            assert success is True
            assert store.session_exists(session_id)


class TestAgentCache:
    """Test agent cache state management."""
    
    def test_update_agent_cache(self):
        """Test updating agent cache state."""
        with tempfile.TemporaryDirectory() as tmpdir:
            store = SessionStore(storage_dir=tmpdir)
            
            session_id = "test-session"
            cache_data = {"cached_docs": ["doc1", "doc2"]}
            
            success = store.update_agent_cache(
                session_id=session_id,
                agent_name="billing",
                cache_data=cache_data,
            )
            
            assert success is True
            
            # Load and verify
            session_data = store.load_session(session_id)
            assert "agent_cache_state" in session_data
            assert "billing" in session_data["agent_cache_state"]
            assert session_data["agent_cache_state"]["billing"] == cache_data
    
    def test_update_agent_cache_creates_session_if_not_exists(self):
        """Test that updating cache creates session if it doesn't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            store = SessionStore(storage_dir=tmpdir)
            
            session_id = "new-session"
            
            success = store.update_agent_cache(
                session_id=session_id,
                agent_name="policy",
                cache_data={"test": "data"},
            )
            
            assert success is True
            assert store.session_exists(session_id)


class TestSessionList:
    """Test listing sessions."""
    
    def test_list_sessions_empty(self):
        """Test listing sessions when none exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            store = SessionStore(storage_dir=tmpdir)
            
            sessions = store.list_sessions()
            
            assert sessions == []
    
    def test_list_sessions_with_multiple(self):
        """Test listing multiple sessions."""
        with tempfile.TemporaryDirectory() as tmpdir:
            store = SessionStore(storage_dir=tmpdir)
            
            # Create multiple sessions
            session1 = store.create_session()
            session2 = store.create_session()
            session3 = store.create_session()
            
            sessions = store.list_sessions()
            
            assert len(sessions) == 3
            
            # Verify structure
            for session in sessions:
                assert "session_id" in session
                assert "created_at" in session
                assert "updated_at" in session
                assert "message_count" in session
    
    def test_list_sessions_sorted_by_updated(self):
        """Test that sessions are sorted by updated_at (most recent first)."""
        with tempfile.TemporaryDirectory() as tmpdir:
            store = SessionStore(storage_dir=tmpdir)
            
            # Create sessions
            session1 = store.create_session(session_id="session-1")
            session2 = store.create_session(session_id="session-2")
            
            # Update session1 (should move to top)
            store.update_conversation_history(
                session_id="session-1",
                user_message="Test",
                assistant_response="Response",
            )
            
            sessions = store.list_sessions()
            
            # Most recently updated should be first
            assert sessions[0]["session_id"] == "session-1"
            assert sessions[1]["session_id"] == "session-2"


class TestSessionDeletion:
    """Test deleting sessions."""
    
    def test_delete_existing_session(self):
        """Test deleting an existing session."""
        with tempfile.TemporaryDirectory() as tmpdir:
            store = SessionStore(storage_dir=tmpdir)
            
            # Create session
            session_data = store.create_session()
            session_id = session_data["session_id"]
            
            # Delete session
            success = store.delete_session(session_id)
            
            assert success is True
            assert not store.session_exists(session_id)
    
    def test_delete_non_existing_session(self):
        """Test deleting non-existing session returns False."""
        with tempfile.TemporaryDirectory() as tmpdir:
            store = SessionStore(storage_dir=tmpdir)
            
            success = store.delete_session("non-existent-id")
            
            assert success is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

