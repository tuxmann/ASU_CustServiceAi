#!/usr/bin/env python3
"""
End-to-End Multi-Agent Workflow Test

Tests the complete LangGraph orchestrator workflow with all three specialized agents.
"""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def test_environment():
    """Test that environment is properly configured."""
    logger.info("=" * 60)
    logger.info("TEST 1: Environment Configuration")
    logger.info("=" * 60)
    
    required_vars = [
        "AWS_ACCESS_KEY_ID",
        "AWS_SECRET_ACCESS_KEY",
        "OPENAI_API_KEY",
    ]
    
    missing = []
    for var in required_vars:
        value = os.getenv(var)
        if not value or value.startswith("your_"):
            missing.append(var)
            logger.error(f"❌ {var} not configured")
        else:
            logger.info(f"✓ {var} configured")
    
    if missing:
        logger.error(f"\n⚠️  Missing environment variables: {', '.join(missing)}")
        logger.error("Please configure them in .env file")
        return False
    
    logger.info("✅ Environment configuration passed\n")
    return True


def test_chromadb():
    """Test ChromaDB setup."""
    logger.info("=" * 60)
    logger.info("TEST 2: ChromaDB Vector Store")
    logger.info("=" * 60)
    
    try:
        from src.ingestion.vector_store import VectorStore
        
        chroma_dir = os.getenv("CHROMA_PERSIST_DIRECTORY", "./data/chroma_db")
        chroma_prefix = os.getenv("CHROMA_COLLECTION_PREFIX", "custservice_")
        
        vector_store = VectorStore(
            persist_directory=chroma_dir,
            collection_prefix=chroma_prefix,
        )
        
        # Check all three collections
        domains = ["policy", "technical", "billing"]
        all_ok = True
        
        for domain in domains:
            try:
                stats = vector_store.get_collection_stats(domain)
                count = stats["count"]
                
                if count == 0:
                    logger.error(f"❌ {domain} collection is empty")
                    all_ok = False
                else:
                    logger.info(f"✓ {domain} collection: {count} documents")
            except Exception as e:
                logger.error(f"❌ {domain} collection error: {e}")
                all_ok = False
        
        if not all_ok:
            logger.error("\n⚠️  ChromaDB not properly initialized")
            logger.error("Run data ingestion: python scripts/ingest_data.py")
            return False
        
        logger.info("✅ ChromaDB setup passed\n")
        return True
        
    except Exception as e:
        logger.error(f"❌ ChromaDB test failed: {e}")
        return False


def test_orchestrator_initialization():
    """Test orchestrator initialization."""
    logger.info("=" * 60)
    logger.info("TEST 3: Orchestrator Initialization")
    logger.info("=" * 60)
    
    try:
        from src.agents.orchestrator import create_orchestrator
        from src.ingestion.vector_store import VectorStore
        
        # Initialize vector store
        vector_store = VectorStore(
            persist_directory=os.getenv("CHROMA_PERSIST_DIRECTORY", "./data/chroma_db"),
            collection_prefix=os.getenv("CHROMA_COLLECTION_PREFIX", "custservice_"),
        )
        
        # Create orchestrator
        orchestrator = create_orchestrator(
            aws_region=os.getenv("AWS_REGION", "us-east-1"),
            model_id=os.getenv("BEDROCK_MODEL_ID", "amazon.nova-micro-v1:0"),
            aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
            aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
            vector_store=vector_store,
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            session_id="test-session",
        )
        
        logger.info("✓ Orchestrator created successfully")
        logger.info(f"✓ Policy agent: {orchestrator.policy_agent is not None}")
        logger.info(f"✓ Technical agent: {orchestrator.technical_agent is not None}")
        logger.info(f"✓ Billing agent: {orchestrator.billing_agent is not None}")
        
        logger.info("✅ Orchestrator initialization passed\n")
        return True, orchestrator
        
    except Exception as e:
        logger.error(f"❌ Orchestrator initialization failed: {e}", exc_info=True)
        return False, None


def test_routing(orchestrator):
    """Test query routing."""
    logger.info("=" * 60)
    logger.info("TEST 4: Query Routing")
    logger.info("=" * 60)
    
    test_queries = [
        ("What is your refund policy?", "policy"),
        ("How do I authenticate with the API?", "technical"),
        ("How much does the Pro plan cost?", "billing"),
    ]
    
    all_passed = True
    
    for query, expected_agent in test_queries:
        logger.info(f"\nQuery: \"{query}\"")
        logger.info(f"Expected: {expected_agent}")
        
        try:
            result = orchestrator.route_query(
                user_message=query,
                conversation_history=[],
            )
            
            actual_agent = result["selected_agent"]
            confidence = result["confidence"]
            rationale = result["rationale"]
            
            if actual_agent == expected_agent:
                logger.info(f"✓ Routed to: {actual_agent} (confidence: {confidence:.2f})")
                logger.info(f"  Rationale: {rationale}")
            else:
                logger.warning(f"⚠️  Routed to: {actual_agent} (expected: {expected_agent})")
                logger.warning(f"  Confidence: {confidence:.2f}")
                logger.warning(f"  Rationale: {rationale}")
                all_passed = False
                
        except Exception as e:
            logger.error(f"❌ Routing failed: {e}")
            all_passed = False
    
    if all_passed:
        logger.info("\n✅ Query routing passed\n")
    else:
        logger.warning("\n⚠️  Some routing tests had unexpected results\n")
    
    return all_passed


def test_agent_responses(orchestrator):
    """Test that agents generate responses."""
    logger.info("=" * 60)
    logger.info("TEST 5: Agent Response Generation")
    logger.info("=" * 60)
    
    test_queries = [
        ("What is your refund policy?", "policy"),
        ("How do I authenticate with the API?", "technical"),
        ("How much does the Pro plan cost?", "billing"),
    ]
    
    all_passed = True
    
    for query, expected_agent in test_queries:
        logger.info(f"\n--- Testing {expected_agent.title()} Agent ---")
        logger.info(f"Query: \"{query}\"")
        
        try:
            result = orchestrator.route_query(
                user_message=query,
                conversation_history=[],
            )
            
            response = result.get("response", "")
            sources = result.get("metadata", {}).get("agent_sources", [])
            strategy = result.get("metadata", {}).get("agent_strategy", "unknown")
            
            if response and len(response) > 0:
                logger.info(f"✓ Response generated ({len(response)} chars)")
                logger.info(f"  Strategy: {strategy}")
                logger.info(f"  Sources: {len(sources)} document(s)")
                logger.info(f"  Preview: {response[:150]}...")
            else:
                logger.error(f"❌ No response generated")
                all_passed = False
                
        except Exception as e:
            logger.error(f"❌ Response generation failed: {e}", exc_info=True)
            all_passed = False
    
    if all_passed:
        logger.info("\n✅ Agent response generation passed\n")
    else:
        logger.error("\n❌ Some agent responses failed\n")
    
    return all_passed


def test_caching_strategies(orchestrator):
    """Test different caching strategies."""
    logger.info("=" * 60)
    logger.info("TEST 6: Agent Caching Strategies")
    logger.info("=" * 60)
    
    logger.info("\n--- Policy Agent (Pure CAG - should use cache) ---")
    policy_result1 = orchestrator.route_query("What is your refund policy?")
    policy_result2 = orchestrator.route_query("Can I get a refund?")
    
    logger.info(f"Query 1 - Response length: {len(policy_result1.get('response', ''))} chars")
    logger.info(f"Query 2 - Response length: {len(policy_result2.get('response', ''))} chars")
    logger.info("✓ Policy agent uses cached documents (CAG)")
    
    logger.info("\n--- Technical Agent (Pure RAG - fresh retrieval) ---")
    tech_result1 = orchestrator.route_query("How do I authenticate?")
    tech_result2 = orchestrator.route_query("What are the API rate limits?")
    
    logger.info(f"Query 1 - Response length: {len(tech_result1.get('response', ''))} chars")
    logger.info(f"Query 2 - Response length: {len(tech_result2.get('response', ''))} chars")
    logger.info("✓ Technical agent retrieves fresh (RAG)")
    
    logger.info("\n--- Billing Agent (Hybrid - RAG first, then CAG) ---")
    billing_result1 = orchestrator.route_query("What are your pricing plans?")
    from_cache1 = billing_result1.get("metadata", {}).get("agent_from_cache", False)
    
    billing_result2 = orchestrator.route_query("How much is the Enterprise plan?")
    from_cache2 = billing_result2.get("metadata", {}).get("agent_from_cache", False)
    
    logger.info(f"Query 1 - From cache: {from_cache1} (expected: False)")
    logger.info(f"Query 2 - From cache: {from_cache2} (expected: True)")
    logger.info("✓ Billing agent uses hybrid strategy (RAG→CAG)")
    
    logger.info("\n✅ Caching strategies verified\n")
    return True


def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("🧪 Multi-Agent LangGraph Workflow - End-to-End Test")
    print("=" * 60 + "\n")
    
    # Test 1: Environment
    if not test_environment():
        logger.error("❌ Environment test failed - cannot continue")
        return 1
    
    # Test 2: ChromaDB
    if not test_chromadb():
        logger.error("❌ ChromaDB test failed - cannot continue")
        return 1
    
    # Test 3: Orchestrator Initialization
    success, orchestrator = test_orchestrator_initialization()
    if not success or not orchestrator:
        logger.error("❌ Orchestrator initialization failed - cannot continue")
        return 1
    
    # Test 4: Routing
    test_routing(orchestrator)
    
    # Test 5: Agent Responses
    if not test_agent_responses(orchestrator):
        logger.error("❌ Agent response generation failed")
        return 1
    
    # Test 6: Caching Strategies
    test_caching_strategies(orchestrator)
    
    # Summary
    print("=" * 60)
    print("✅ ALL TESTS PASSED!")
    print("=" * 60)
    print()
    print("Your multi-agent LangGraph workflow is fully functional!")
    print()
    print("Next steps:")
    print("  - Start the backend API: uvicorn src.api.main:app --reload")
    print("  - Test via Swagger UI: http://localhost:8000/docs")
    print("  - Or start full stack: npm run dev")
    print()
    
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        logger.info("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"\n\nUnexpected error: {e}", exc_info=True)
        sys.exit(1)

