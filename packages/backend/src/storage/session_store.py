"""
Session Storage Module

Manages session persistence to disk using JSON files.
"""

import json
import logging
from datetime import datetime, UTC
from pathlib import Path
from typing import Any, Dict, List, Optional
from uuid import uuid4

logger = logging.getLogger(__name__)


class SessionStore:
    """
    Manages chat session persistence.
    
    Sessions are stored as JSON files in the configured directory.
    Each session contains conversation history and agent cache state.
    """
    
    def __init__(self, storage_dir: str = "./data/sessions"):
        """
        Initialize session store.
        
        Args:
            storage_dir: Directory path for storing session JSON files
        """
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"Session store initialized at: {self.storage_dir}")
    
    def _get_session_path(self, session_id: str) -> Path:
        """
        Get file path for a session.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Path to session JSON file
        """
        return self.storage_dir / f"{session_id}.json"
    
    def generate_session_id(self) -> str:
        """
        Generate a new unique session ID.
        
        Returns:
            UUID string for new session
        """
        session_id = str(uuid4())
        logger.debug(f"Generated new session ID: {session_id}")
        return session_id
    
    def create_session(self, session_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Create a new session.
        
        Args:
            session_id: Optional session ID (generates if not provided)
            
        Returns:
            Session data dictionary
        """
        if session_id is None:
            session_id = self.generate_session_id()
        
        now = datetime.now(UTC).isoformat()
        
        session_data = {
            "session_id": session_id,
            "created_at": now,
            "updated_at": now,
            "conversation_history": [],
            "agent_cache_state": {},
        }
        
        # Save to disk
        self.save_session(session_id, session_data)
        
        logger.info(f"Created new session: {session_id}")
        return session_data
    
    def session_exists(self, session_id: str) -> bool:
        """
        Check if a session exists.
        
        Args:
            session_id: Session identifier
            
        Returns:
            True if session exists, False otherwise
        """
        return self._get_session_path(session_id).exists()
    
    def load_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Load a session from disk.
        
        Args:
            session_id: Session identifier
            
        Returns:
            Session data dictionary, or None if not found
        """
        session_path = self._get_session_path(session_id)
        
        if not session_path.exists():
            logger.warning(f"Session not found: {session_id}")
            return None
        
        try:
            with open(session_path, "r") as f:
                session_data = json.load(f)
            
            logger.debug(f"Loaded session: {session_id}")
            return session_data
            
        except (json.JSONDecodeError, IOError) as e:
            logger.error(f"Error loading session {session_id}: {e}", exc_info=True)
            return None
    
    def save_session(self, session_id: str, session_data: Dict[str, Any]) -> bool:
        """
        Save a session to disk.
        
        Args:
            session_id: Session identifier
            session_data: Session data to save
            
        Returns:
            True if successful, False otherwise
        """
        session_path = self._get_session_path(session_id)
        
        # Update timestamp
        session_data["updated_at"] = datetime.now(UTC).isoformat()
        
        try:
            with open(session_path, "w") as f:
                json.dump(session_data, f, indent=2)
            
            logger.debug(f"Saved session: {session_id}")
            return True
            
        except IOError as e:
            logger.error(f"Error saving session {session_id}: {e}", exc_info=True)
            return False
    
    def update_conversation_history(
        self,
        session_id: str,
        user_message: str,
        assistant_response: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> bool:
        """
        Add a message exchange to conversation history.
        
        Args:
            session_id: Session identifier
            user_message: User's message
            assistant_response: Assistant's response
            metadata: Optional metadata (agent, sources, etc.)
            
        Returns:
            True if successful, False otherwise
        """
        # Load or create session
        session_data = self.load_session(session_id)
        if session_data is None:
            session_data = self.create_session(session_id)
        
        # Add messages to history
        session_data["conversation_history"].append({
            "role": "user",
            "content": user_message,
            "timestamp": datetime.now(UTC).isoformat(),
        })
        
        assistant_message = {
            "role": "assistant",
            "content": assistant_response,
            "timestamp": datetime.now(UTC).isoformat(),
        }
        
        if metadata:
            assistant_message["metadata"] = metadata
        
        session_data["conversation_history"].append(assistant_message)
        
        # Save updated session
        return self.save_session(session_id, session_data)
    
    def update_agent_cache(
        self,
        session_id: str,
        agent_name: str,
        cache_data: Dict[str, Any],
    ) -> bool:
        """
        Update agent cache state for a session.
        
        Args:
            session_id: Session identifier
            agent_name: Name of the agent (billing, technical, policy)
            cache_data: Cache data to store
            
        Returns:
            True if successful, False otherwise
        """
        # Load or create session
        session_data = self.load_session(session_id)
        if session_data is None:
            session_data = self.create_session(session_id)
        
        # Update agent cache
        if "agent_cache_state" not in session_data:
            session_data["agent_cache_state"] = {}
        
        session_data["agent_cache_state"][agent_name] = cache_data
        
        # Save updated session
        return self.save_session(session_id, session_data)
    
    def list_sessions(self) -> List[Dict[str, Any]]:
        """
        List all sessions with metadata.
        
        Returns:
            List of session metadata dictionaries
        """
        sessions = []
        
        for session_file in self.storage_dir.glob("*.json"):
            try:
                with open(session_file, "r") as f:
                    session_data = json.load(f)
                
                # Extract metadata
                sessions.append({
                    "session_id": session_data["session_id"],
                    "created_at": session_data["created_at"],
                    "updated_at": session_data["updated_at"],
                    "message_count": len(session_data.get("conversation_history", [])),
                })
                
            except (json.JSONDecodeError, IOError, KeyError) as e:
                logger.error(f"Error reading session file {session_file}: {e}")
                continue
        
        # Sort by updated_at (most recent first)
        sessions.sort(key=lambda x: x["updated_at"], reverse=True)
        
        logger.debug(f"Listed {len(sessions)} sessions")
        return sessions
    
    def delete_session(self, session_id: str) -> bool:
        """
        Delete a session from disk.
        
        Args:
            session_id: Session identifier
            
        Returns:
            True if successful, False otherwise
        """
        session_path = self._get_session_path(session_id)
        
        if not session_path.exists():
            logger.warning(f"Cannot delete non-existent session: {session_id}")
            return False
        
        try:
            session_path.unlink()
            logger.info(f"Deleted session: {session_id}")
            return True
            
        except IOError as e:
            logger.error(f"Error deleting session {session_id}: {e}", exc_info=True)
            return False


def create_session_store(storage_dir: str = "./data/sessions") -> SessionStore:
    """
    Factory function to create a SessionStore instance.
    
    Args:
        storage_dir: Directory path for storing session JSON files
        
    Returns:
        Configured SessionStore instance
    """
    return SessionStore(storage_dir=storage_dir)

