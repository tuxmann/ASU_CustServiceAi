"""
FastAPI Main Application

Entry point for the Customer Service AI backend API.
Configures middleware, routes, and error handling.
"""

import logging
import os
from datetime import datetime, UTC
from typing import Any, Dict, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Global orchestrator instance
_orchestrator: Optional[Any] = None


# Lifespan context manager for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for FastAPI app.
    
    Handles startup and shutdown events.
    """
    global _orchestrator
    
    # Startup
    logger.info("🚀 Starting Customer Service AI Backend API")
    logger.info("API Documentation available at: http://localhost:8000/docs")
    
    # Initialize session store
    session_store_path = os.getenv("SESSION_STORAGE_PATH", "./data/sessions")
    session_store = create_session_store(session_store_path)
    set_session_store(session_store)
    logger.info("✓ Session store initialized")
    
    # Initialize routing analytics
    log_directory = os.getenv("LOG_DIRECTORY", "./logs")
    routing_analytics = create_routing_analytics(log_directory)
    set_routing_analytics(routing_analytics)
    set_chat_analytics(routing_analytics)
    logger.info("✓ Routing analytics initialized")
    
    # Initialize LangGraph Orchestrator with specialized agents
    try:
        _orchestrator = initialize_orchestrator()
        set_chat_orchestrator(_orchestrator)
        logger.info("✓ LangGraph orchestrator initialized with specialized agents")
    except Exception as e:
        logger.error(f"Failed to initialize orchestrator: {e}", exc_info=True)
        logger.warning("⚠️  API will run in placeholder mode without orchestrator")
        _orchestrator = None
    
    yield
    
    # Shutdown
    logger.info("👋 Shutting down Customer Service AI Backend API")


def initialize_orchestrator():
    """
    Initialize the LangGraph orchestrator with all dependencies.
    
    Returns:
        OrchestratorAgent instance
        
    Raises:
        ValueError: If required environment variables are missing
    """
    from ..agents.orchestrator import create_orchestrator
    from ..ingestion.vector_store import VectorStore
    
    # Get environment variables
    aws_region = os.getenv("AWS_REGION", "us-east-1")
    aws_access_key_id = os.getenv("AWS_ACCESS_KEY_ID")
    aws_secret_access_key = os.getenv("AWS_SECRET_ACCESS_KEY")
    aws_session_token = os.getenv("AWS_SESSION_TOKEN")  # For short-term credentials
    aws_bearer_token = os.getenv("AWS_BEARER_TOKEN_BEDROCK")  # For Bedrock API keys
    bedrock_model_id = os.getenv("BEDROCK_MODEL_ID", "amazon.nova-micro-v1:0")
    openai_api_key = os.getenv("OPENAI_API_KEY")
    chroma_persist_dir = os.getenv("CHROMA_PERSIST_DIRECTORY", "./data/chroma_db")
    chroma_collection_prefix = os.getenv("CHROMA_COLLECTION_PREFIX", "custservice_")
    
    # Validate required credentials - either standard AWS creds OR bearer token
    has_standard_creds = aws_access_key_id and aws_secret_access_key
    has_bearer_token = aws_bearer_token and aws_bearer_token != "PASTE_YOUR_AWS_TOKEN_HERE"
    
    if not has_standard_creds and not has_bearer_token:
        raise ValueError(
            "AWS credentials not found. Set either:\n"
            "  - AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY (standard credentials)\n"
            "  - AWS_BEARER_TOKEN_BEDROCK (Bedrock API key)"
        )
    
    if not openai_api_key:
        raise ValueError(
            "OpenAI API key not found. Set OPENAI_API_KEY environment variable."
        )
    
    logger.info("Initializing VectorStore...")
    # Initialize VectorStore
    vector_store = VectorStore(
        persist_directory=chroma_persist_dir,
        collection_prefix=chroma_collection_prefix,
    )
    
    # Create/load collections
    vector_store.create_collections()
    
    # Verify collections exist
    try:
        policy_stats = vector_store.get_collection_stats("policy")
        technical_stats = vector_store.get_collection_stats("technical")
        billing_stats = vector_store.get_collection_stats("billing")
        
        logger.info(f"  - Policy documents: {policy_stats['count']}")
        logger.info(f"  - Technical documents: {technical_stats['count']}")
        logger.info(f"  - Billing documents: {billing_stats['count']}")
        
        if policy_stats['count'] == 0 or technical_stats['count'] == 0 or billing_stats['count'] == 0:
            logger.warning(
                "⚠️  Some collections are empty. Run data ingestion: "
                "python scripts/ingest_data.py"
            )
    except Exception as e:
        logger.warning(f"Could not verify collections: {e}")
        logger.warning("⚠️  Make sure to run data ingestion: python scripts/ingest_data.py")
    
    logger.info("Initializing LangGraph Orchestrator...")
    
    # If using bearer token, set it as environment variable for boto3
    if has_bearer_token:
        logger.info("Using AWS Bedrock API key (bearer token)")
        os.environ["AWS_BEDROCK_API_KEY"] = aws_bearer_token
    
    # Create orchestrator with full agent integration
    orchestrator = create_orchestrator(
        aws_region=aws_region,
        model_id=bedrock_model_id,
        aws_access_key_id=aws_access_key_id,
        aws_secret_access_key=aws_secret_access_key,
        aws_session_token=aws_session_token,  # Support short-term credentials
        aws_bearer_token=aws_bearer_token,  # Support Bedrock API keys
        vector_store=vector_store,
        openai_api_key=openai_api_key,
        session_id="default",  # Will be overridden per request
    )
    
    return orchestrator


def get_orchestrator():
    """Get the global orchestrator instance."""
    return _orchestrator


# Initialize FastAPI app
app = FastAPI(
    title="Customer Service AI API",
    description="Backend API for multi-agent customer service system with streaming responses",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)


# Configure CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # Frontend dev server
        "http://127.0.0.1:3000",  # Alternative localhost
    ],
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Global exception handler for unhandled errors.
    
    Returns structured JSON error response.
    """
    logger.error(
        f"Unhandled exception: {exc}",
        exc_info=True,
        extra={
            "path": request.url.path,
            "method": request.method,
        }
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal Server Error",
            "message": "An unexpected error occurred. Please try again later.",
            "timestamp": datetime.now(UTC).isoformat(),
        },
    )


# Validation error handler
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
) -> JSONResponse:
    """
    Handler for request validation errors.
    
    Returns detailed validation error information.
    """
    logger.warning(
        f"Validation error: {exc}",
        extra={
            "path": request.url.path,
            "errors": exc.errors(),
        }
    )
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "Validation Error",
            "message": "Invalid request data",
            "details": exc.errors(),
            "timestamp": datetime.now(UTC).isoformat(),
        },
    )


# Health check endpoint
@app.get(
    "/health",
    tags=["System"],
    summary="Health Check",
)
async def health_check() -> Dict[str, Any]:
    """
    Health check endpoint.
    
    Returns the system health status and timestamp.
    
    Returns:
        dict: Health status information
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now(UTC).isoformat(),
        "version": app.version,
        "service": "customer-service-ai",
    }


# Root endpoint
@app.get(
    "/",
    tags=["System"],
    summary="API Root",
)
async def root() -> Dict[str, str]:
    """
    Root endpoint with API information.
    
    Returns:
        dict: API welcome message and documentation links
    """
    return {
        "message": "Customer Service AI Backend API",
        "version": app.version,
        "docs": "/docs",
        "health": "/health",
        "api": "/api/v1",
    }


# Import routers
from .chat import chat_router, set_routing_analytics as set_chat_analytics, set_orchestrator as set_chat_orchestrator
from .sessions import sessions_router, set_session_store
from .analytics import analytics_router, set_routing_analytics
from ..storage.session_store import create_session_store
from ..logging.analytics import create_routing_analytics

# API v1 root router
from fastapi import APIRouter

api_v1_router = APIRouter(prefix="/api/v1", tags=["API v1"])


@api_v1_router.get("/")
async def api_v1_root() -> Dict[str, Any]:
    """
    API v1 root endpoint.
    
    Returns:
        dict: Available v1 endpoints
    """
    return {
        "message": "Customer Service AI API v1",
        "endpoints": {
            "chat": "POST /api/v1/chat",
            "sessions": "GET /api/v1/sessions",
            "session_detail": "GET /api/v1/sessions/{session_id}",
            "analytics": "GET /api/v1/analytics/routing",
        },
    }


# Include routers
app.include_router(api_v1_router)
app.include_router(chat_router)
app.include_router(sessions_router)
app.include_router(analytics_router)


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )

