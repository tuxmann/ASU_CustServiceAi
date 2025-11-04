"""
Pydantic Models for API Requests and Responses

Defines data validation models for the Customer Service AI API.
"""

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, ConfigDict, Field
from uuid import uuid4


# ========== Chat Models ==========

class ChatRequest(BaseModel):
    """
    Request model for chat endpoint.
    
    Attributes:
        message: User's question or message
        session_id: Optional session identifier for conversation continuity
    """
    message: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="User's question or message",
        examples=["What are your pricing plans?"],
    )
    session_id: Optional[str] = Field(
        default=None,
        description="Session ID for conversation continuity",
        examples=["550e8400-e29b-41d4-a716-446655440000"],
    )


class StreamEventType(str):
    """Stream event type constants."""
    ROUTING = "routing"
    TOKEN = "token"
    COMPLETE = "complete"
    ERROR = "error"


class StreamEvent(BaseModel):
    """
    Base model for SSE stream events.
    
    Attributes:
        type: Event type (routing, token, complete, error)
        content: Event content/payload
        metadata: Additional event metadata
    """
    type: Literal["routing", "token", "complete", "error"]
    content: str = Field(default="", description="Event content")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Event metadata")


class RoutingEvent(StreamEvent):
    """
    Routing decision event.
    
    Sent when orchestrator selects an agent.
    """
    type: Literal["routing"] = "routing"
    
    model_config = ConfigDict(json_schema_extra={
            "example": {
                "type": "routing",
                "content": "Routing to Billing Agent...",
                "metadata": {
                    "selected_agent": "billing",
                    "confidence": 0.95,
                    "rationale": "Query relates to pricing and payment",
                },
            }
        })


class TokenEvent(StreamEvent):
    """
    Token streaming event.
    
    Sent for each token/chunk of AI response.
    """
    type: Literal["token"] = "token"
    
    model_config = ConfigDict(json_schema_extra={
            "example": {
                "type": "token",
                "content": "Our pricing plans include ",
                "metadata": {},
            }
        })


class CompleteEvent(StreamEvent):
    """
    Completion event.
    
    Sent when response generation is complete.
    """
    type: Literal["complete"] = "complete"
    
    model_config = ConfigDict(json_schema_extra={
            "example": {
                "type": "complete",
                "content": "Response generation complete",
                "metadata": {
                    "session_id": "550e8400-e29b-41d4-a716-446655440000",
                    "agent": "billing",
                    "sources": ["pricing-plans.md"],
                    "strategy": "hybrid",
                    "total_tokens": 150,
                },
            }
        })


class ErrorEvent(StreamEvent):
    """
    Error event.
    
    Sent when an error occurs during streaming.
    """
    type: Literal["error"] = "error"
    
    model_config = ConfigDict(json_schema_extra={
            "example": {
                "type": "error",
                "content": "AI service temporarily unavailable",
                "metadata": {
                    "error_code": "llm_unavailable",
                    "retryable": True,
                },
            }
        })


# ========== Session Models ==========

class SessionMetadata(BaseModel):
    """
    Session metadata.
    
    Attributes:
        session_id: Unique session identifier
        created_at: Session creation timestamp
        updated_at: Last update timestamp
        message_count: Number of messages in conversation
    """
    session_id: str
    created_at: str
    updated_at: str
    message_count: int = 0


class SessionDetail(BaseModel):
    """
    Detailed session information.
    
    Attributes:
        session_id: Unique session identifier
        created_at: Session creation timestamp
        updated_at: Last update timestamp
        conversation_history: List of conversation messages
        agent_cache_state: Cached state for agents (if any)
    """
    session_id: str
    created_at: str
    updated_at: str
    conversation_history: List[Dict[str, Any]] = Field(default_factory=list)
    agent_cache_state: Optional[Dict[str, Any]] = None


class SessionListResponse(BaseModel):
    """
    Response for session list endpoint.
    
    Attributes:
        sessions: List of session metadata
        total: Total number of sessions
    """
    sessions: List[SessionMetadata]
    total: int


# ========== Analytics Models ==========

class RoutingStatistics(BaseModel):
    """
    Routing analytics statistics.
    
    Attributes:
        total_queries: Total number of queries processed
        queries_by_agent: Query counts per agent
        average_confidence: Average routing confidence scores
        average_response_time_ms: Average response time in milliseconds
        date_range: Date range for the statistics
    """
    total_queries: int = 0
    queries_by_agent: Dict[str, int] = Field(default_factory=dict)
    average_confidence: Dict[str, float] = Field(default_factory=dict)
    average_response_time_ms: float = 0.0
    date_range: Dict[str, Optional[str]] = Field(default_factory=dict)
    
    model_config = ConfigDict(json_schema_extra={
            "example": {
                "total_queries": 150,
                "queries_by_agent": {
                    "billing": 45,
                    "technical": 75,
                    "policy": 30,
                },
                "average_confidence": {
                    "billing": 0.92,
                    "technical": 0.88,
                    "policy": 0.95,
                },
                "average_response_time_ms": 1250.5,
                "date_range": {
                    "start": "2025-10-27T00:00:00Z",
                    "end": "2025-11-03T23:59:59Z",
                },
            }
        })

