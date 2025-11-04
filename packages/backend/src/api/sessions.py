"""
Session Management Endpoints

Provides endpoints for session retrieval and management.
"""

import logging
from typing import List

from fastapi import APIRouter, HTTPException, status

from .models import SessionDetail, SessionListResponse, SessionMetadata
from ..storage.session_store import SessionStore

logger = logging.getLogger(__name__)

# Create sessions router
sessions_router = APIRouter(prefix="/api/v1/sessions", tags=["Sessions"])

# Global session store (will be initialized in main.py)
_session_store: SessionStore = None


def set_session_store(session_store: SessionStore):
    """
    Set the global session store instance.
    
    Args:
        session_store: SessionStore instance to use
    """
    global _session_store
    _session_store = session_store


def get_session_store() -> SessionStore:
    """
    Get the global session store instance.
    
    Returns:
        SessionStore instance
        
    Raises:
        HTTPException: If session store not initialized
    """
    if _session_store is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Session store not initialized",
        )
    return _session_store


@sessions_router.get(
    "",
    response_model=SessionListResponse,
    summary="List All Sessions",
    description="Returns a list of all session IDs with metadata (created_at, updated_at, message_count)",
)
async def list_sessions() -> SessionListResponse:
    """
    List all sessions with metadata.
    
    Returns:
        SessionListResponse with list of sessions and total count
    """
    session_store = get_session_store()
    
    try:
        sessions_data = session_store.list_sessions()
        
        # Convert to Pydantic models
        sessions = [
            SessionMetadata(**session_data)
            for session_data in sessions_data
        ]
        
        logger.info(f"Listed {len(sessions)} sessions")
        
        return SessionListResponse(
            sessions=sessions,
            total=len(sessions),
        )
        
    except Exception as e:
        logger.error(f"Error listing sessions: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list sessions",
        )


@sessions_router.get(
    "/{session_id}",
    response_model=SessionDetail,
    summary="Get Session Details",
    description="Returns full session details including conversation history and agent cache state",
)
async def get_session(session_id: str) -> SessionDetail:
    """
    Get detailed session information.
    
    Args:
        session_id: Session identifier
        
    Returns:
        SessionDetail with full conversation history
        
    Raises:
        HTTPException: If session not found
    """
    session_store = get_session_store()
    
    try:
        session_data = session_store.load_session(session_id)
        
        if session_data is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Session {session_id} not found",
            )
        
        logger.info(f"Retrieved session: {session_id}")
        
        return SessionDetail(**session_data)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving session {session_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve session",
        )


@sessions_router.delete(
    "/{session_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete Session",
    description="Deletes a session and all associated data",
)
async def delete_session(session_id: str):
    """
    Delete a session.
    
    Args:
        session_id: Session identifier
        
    Raises:
        HTTPException: If session not found or deletion fails
    """
    session_store = get_session_store()
    
    try:
        success = session_store.delete_session(session_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Session {session_id} not found",
            )
        
        logger.info(f"Deleted session: {session_id}")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting session {session_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete session",
        )

