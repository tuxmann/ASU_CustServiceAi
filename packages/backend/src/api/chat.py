"""
Chat Endpoint with SSE Streaming

Implements the streaming chat endpoint that integrates with the LangGraph orchestrator.
"""

import json
import logging
from typing import AsyncIterator, Optional
from uuid import uuid4

import asyncio
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import StreamingResponse

from .models import (
    ChatRequest,
    CompleteEvent,
    ErrorEvent,
    RoutingEvent,
    StreamEvent,
    TokenEvent,
)
from .sessions import get_session_store

logger = logging.getLogger(__name__)

# Create chat router
chat_router = APIRouter(prefix="/api/v1", tags=["Chat"])

# Global routing analytics (will be initialized in main.py)
_routing_analytics = None

# Global orchestrator instance (will be initialized in main.py)
_orchestrator = None


def set_routing_analytics(analytics):
    """Set the global routing analytics instance."""
    global _routing_analytics
    _routing_analytics = analytics


def get_routing_analytics():
    """Get the global routing analytics instance."""
    return _routing_analytics


def set_orchestrator(orchestrator):
    """Set the global orchestrator instance."""
    global _orchestrator
    _orchestrator = orchestrator


def get_orchestrator():
    """Get the global orchestrator instance."""
    return _orchestrator


async def create_stream_events(
    message: str,
    session_id: str,
    orchestrator = None,
    session_store = None,
    routing_analytics = None,
    start_time: float = None,
) -> AsyncIterator[str]:
    """
    Generate SSE events for streaming chat response.
    
    Args:
        message: User's message
        session_id: Session identifier
        orchestrator: LangGraph orchestrator instance
        session_store: SessionStore instance
        routing_analytics: RoutingAnalytics instance
        start_time: Request start time for response time calculation
        
    Yields:
        SSE-formatted event strings
    """
    import time
    
    assistant_response = ""
    agent_name = "technical"
    agent_metadata = {}
    routing_confidence = 0.0
    routing_rationale = ""
    
    try:
        # If no orchestrator, use placeholder streaming
        if orchestrator is None:
            logger.warning("No orchestrator available, using placeholder streaming")
            
            # Send routing event
            agent_name = "technical"
            routing_confidence = 0.85
            routing_rationale = "Placeholder routing decision"
            
            routing_event = RoutingEvent(
                content="Routing to Technical Agent...",
                metadata={
                    "selected_agent": agent_name,
                    "confidence": routing_confidence,
                    "rationale": routing_rationale,
                },
            )
            yield f"data: {routing_event.model_dump_json()}\n\n"
            
            # Send token events (simulated)
            placeholder_response = (
                "I'm a placeholder response. The orchestrator integration "
                "will be completed in the next phase of development."
            )
            assistant_response = placeholder_response
            
            words = placeholder_response.split()
            for word in words:
                token_event = TokenEvent(
                    content=f"{word} ",
                    metadata={},
                )
                yield f"data: {token_event.model_dump_json()}\n\n"
                await asyncio.sleep(0)  # Allow event loop to process
            
            # Send complete event
            agent_metadata = {
                "agent": agent_name,
                "sources": [],
                "strategy": "placeholder",
                "confidence": 0.85,
            }
            
            complete_event = CompleteEvent(
                content="Response complete",
                metadata={
                    "session_id": session_id,
                    "agent": agent_name,
                    "sources": [],
                    "total_tokens": len(words),
                },
            )
            yield f"data: {complete_event.model_dump_json()}\n\n"
            
        else:
            # Real orchestrator integration
            logger.info(f"Processing message via orchestrator (session: {session_id})")
            
            # Route query through orchestrator
            result = orchestrator.route_query(
                user_message=message,
                conversation_history=[],  # Will be loaded from session in Story 4.3
            )
            
            # Send routing event
            agent_name = result["selected_agent"]
            routing_confidence = result.get("routing_confidence", 0.0)
            routing_rationale = result.get("routing_rationale", "")
            
            routing_event = RoutingEvent(
                content=f"Routing to {agent_name.title()} Agent...",
                metadata={
                    "selected_agent": agent_name,
                    "confidence": routing_confidence,
                    "rationale": routing_rationale,
                },
            )
            yield f"data: {routing_event.model_dump_json()}\n\n"
            
            # Send response tokens
            # Note: For true streaming, we would need to modify the orchestrator
            # to yield tokens instead of returning complete response
            # For now, we simulate token streaming by splitting the response
            response_text = result.get("response", "")
            assistant_response = response_text
            
            words = response_text.split()
            
            for word in words:
                token_event = TokenEvent(
                    content=f"{word} ",
                    metadata={},
                )
                yield f"data: {token_event.model_dump_json()}\n\n"
            
            # Prepare agent metadata
            agent_metadata = {
                "agent": agent_name,
                "sources": result.get("metadata", {}).get("agent_sources", []),
                "strategy": result.get("metadata", {}).get("agent_strategy", "unknown"),
                "confidence": result.get("metadata", {}).get("agent_confidence", 0.0),
            }
            
            # Send complete event
            complete_event = CompleteEvent(
                content="Response complete",
                metadata={
                    "session_id": session_id,
                    **agent_metadata,
                    "total_tokens": len(words),
                },
            )
            yield f"data: {complete_event.model_dump_json()}\n\n"
            
    except Exception as e:
        logger.error(f"Error during streaming: {e}", exc_info=True)
        
        # Send error event
        error_event = ErrorEvent(
            content="An error occurred while processing your request. Please try again.",
            metadata={
                "error_code": "streaming_error",
                "retryable": True,
            },
        )
        yield f"data: {error_event.model_dump_json()}\n\n"
        return
    
    # Save conversation to session store (after streaming completes)
    if session_store and assistant_response:
        try:
            session_store.update_conversation_history(
                session_id=session_id,
                user_message=message,
                assistant_response=assistant_response,
                metadata=agent_metadata,
            )
            logger.debug(f"Saved conversation to session: {session_id}")
        except Exception as e:
            logger.error(f"Error saving conversation to session: {e}", exc_info=True)
    
    # Log routing event to analytics
    if routing_analytics:
        try:
            response_time_ms = None
            if start_time:
                response_time_ms = (time.time() - start_time) * 1000
            
            routing_analytics.log_routing_event(
                session_id=session_id,
                user_query=message,
                selected_agent=agent_name,
                confidence=routing_confidence,
                routing_rationale=routing_rationale,
                response_time_ms=response_time_ms,
                metadata=agent_metadata,
            )
            logger.debug(f"Logged routing event for session: {session_id}")
        except Exception as e:
            logger.error(f"Error logging routing event: {e}", exc_info=True)


@chat_router.post(
    "/chat",
    summary="Stream Chat Response",
    description="Send a message and receive a streaming AI response via Server-Sent Events (SSE)",
    response_class=StreamingResponse,
)
async def stream_chat(request: ChatRequest):
    """
    Streaming chat endpoint.
    
    Accepts a user message and returns a streaming response with:
    1. Routing decision event
    2. Token events (word-by-word AI response)
    3. Completion event with metadata
    
    Args:
        request: Chat request with message and optional session_id
        
    Returns:
        StreamingResponse with SSE events
    """
    # Generate session ID if not provided
    session_id = request.session_id or str(uuid4())
    
    logger.info(
        f"Chat request received",
        extra={
            "session_id": session_id,
            "message_length": len(request.message),
        }
    )
    
    # Get the global orchestrator instance
    orchestrator = get_orchestrator()
    
    if orchestrator is None:
        logger.warning("Orchestrator not available - using placeholder mode")
    
    # Get session store
    try:
        session_store = get_session_store()
    except HTTPException:
        session_store = None
        logger.warning("Session store not available")
    
    # Get routing analytics
    routing_analytics = get_routing_analytics()
    
    # Track start time for response time calculation
    import time
    start_time = time.time()
    
    try:
        return StreamingResponse(
            create_stream_events(
                message=request.message,
                session_id=session_id,
                orchestrator=orchestrator,
                session_store=session_store,
                routing_analytics=routing_analytics,
                start_time=start_time,
            ),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",
            },
        )
    except Exception as e:
        logger.error(f"Failed to initialize streaming: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to initialize chat stream. Please try again later.",
        )

