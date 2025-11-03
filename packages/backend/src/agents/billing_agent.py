"""
Billing Support Agent - Hybrid RAG/CAG Strategy

This agent combines the best of both worlds:
- First query in session: RAG (retrieve from ChromaDB)
- Subsequent queries: CAG (use cached documents)

This provides:
- Accurate first response (fresh retrieval)
- Fast subsequent responses (cached context)
- Optimal for billing queries where session context matters
"""

import logging
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser

from ..ingestion.vector_store import VectorStore
from ..ingestion.embedder import EmbeddingGenerator

logger = logging.getLogger(__name__)


@dataclass
class SessionCache:
    """
    Session-level document cache for hybrid strategy.
    
    Attributes:
        documents: Cached document contents
        metadata: Document metadata
        created_at: When cache was created
        query_count: Number of queries served from this cache
    """
    documents: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    query_count: int = 0
    
    def is_empty(self) -> bool:
        """Check if cache is empty."""
        return len(self.documents) == 0
    
    def add_documents(self, docs: List[Dict[str, Any]]) -> None:
        """Add documents to cache."""
        self.documents.extend(docs)
        self.metadata["document_count"] = len(self.documents)
    
    def increment_query_count(self) -> None:
        """Increment the query counter."""
        self.query_count += 1
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "document_count": len(self.documents),
            "created_at": self.created_at.isoformat(),
            "query_count": self.query_count,
            "metadata": self.metadata,
        }


@dataclass
class BillingResponse:
    """
    Response from the Billing Agent.
    
    Attributes:
        answer: Generated answer
        sources: List of source documents
        strategy_used: "rag" or "cag"
        from_cache: Whether response used cached docs
        retrieved_count: Number of documents (retrieved or cached)
        confidence: Confidence score
        query_time_ms: Retrieval/cache time
    """
    answer: str
    sources: List[str] = field(default_factory=list)
    strategy_used: str = "rag"  # "rag" or "cag"
    from_cache: bool = False
    retrieved_count: int = 0
    confidence: float = 0.0
    query_time_ms: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "answer": self.answer,
            "sources": self.sources,
            "strategy_used": self.strategy_used,
            "from_cache": self.from_cache,
            "retrieved_count": self.retrieved_count,
            "confidence": self.confidence,
            "query_time_ms": self.query_time_ms,
        }


class BillingAgent:
    """
    Billing Support Agent using Hybrid RAG/CAG strategy.
    
    Strategy:
    1. First query in session: RAG (retrieve from ChromaDB + cache results)
    2. Subsequent queries: CAG (use cached documents from step 1)
    
    This combines:
    - Freshness of RAG for initial query
    - Speed of CAG for follow-up questions
    - Session-scoped caching for conversation context
    
    Ideal for: Billing queries where users ask multiple related questions
    """
    
    def __init__(
        self,
        vector_store: VectorStore,
        openai_api_key: str,
        model: str = "gpt-3.5-turbo",
        temperature: float = 0.0,
        top_k: int = 5,
        session_id: Optional[str] = None,
    ):
        """
        Initialize the Billing Agent.
        
        Args:
            vector_store: VectorStore instance
            openai_api_key: OpenAI API key
            model: OpenAI model (gpt-3.5-turbo or gpt-4)
            temperature: Temperature for generation
            top_k: Number of documents to retrieve on first query
            session_id: Session identifier for cache scoping
        """
        self.vector_store = vector_store
        self.openai_api_key = openai_api_key
        self.model = model
        self.top_k = top_k
        self.session_id = session_id or "default"
        
        # Session cache (empty initially)
        self.session_cache = SessionCache()
        
        # Initialize OpenAI LLM
        self.llm = ChatOpenAI(
            api_key=openai_api_key,
            model=model,
            temperature=temperature,
        )
        
        # Initialize embedding generator (for RAG retrieval)
        self.embedding_generator = EmbeddingGenerator(
            api_key=openai_api_key,
            model="text-embedding-ada-002",
        )
        
        # Build the chain
        self.chain = self._build_chain()
        
        logger.info(
            f"BillingAgent initialized (session={self.session_id}, "
            f"model={model}, strategy=hybrid)"
        )
    
    def _build_chain(self) -> Any:
        """
        Build the LangChain chain for response generation.
        
        Works for both RAG and CAG contexts.
        
        Returns:
            Compiled chain
        """
        template = """You are a Billing Support Assistant. You help users with billing questions, pricing, invoices, and payment issues.

Your role:
- Provide accurate billing information based on the documentation provided
- Reference specific billing documents when answering
- Include pricing details and policy information
- Be clear about charges, refunds, and payment terms
- If information is not in the provided documents, say so

Billing Documentation:
{context}

User Question: {question}

Instructions:
1. Answer based on the billing documentation above
2. Include specific citations (e.g., "According to the Pricing Plans...")
3. Provide clear pricing information when relevant
4. Explain billing policies clearly
5. If the information is not available, say "I don't have that information in the current billing documentation"

Answer:"""
        
        prompt = ChatPromptTemplate.from_template(template)
        
        def format_inputs(inputs):
            return {
                "context": inputs["context"],
                "question": inputs["question"]
            }
        
        chain = (
            format_inputs
            | prompt
            | self.llm
            | StrOutputParser()
        )
        
        return chain
    
    def _retrieve_and_cache_documents(
        self,
        query: str,
        top_k: Optional[int] = None
    ) -> tuple[List[Dict[str, Any]], float]:
        """
        Retrieve documents from ChromaDB and cache them (RAG path).
        
        This is called on the FIRST query in a session.
        
        Args:
            query: User's question
            top_k: Number of documents to retrieve
            
        Returns:
            Tuple of (retrieved documents, query time)
        """
        import time
        
        k = top_k or self.top_k
        
        logger.info(
            f"[RAG] First query in session - retrieving top-{k} billing documents"
        )
        
        start_time = time.time()
        
        try:
            # Generate query embedding
            query_embedding = self.embedding_generator.generate_embedding_for_query(query)
            
            # Search billing_docs collection
            results = self.vector_store.search(
                query=query,
                agent_domain="billing",
                n_results=k,
                query_embedding=query_embedding,
            )
            
            query_time_ms = (time.time() - start_time) * 1000
            
            # Convert results to document format
            documents = []
            for result in results["results"]:
                doc = {
                    "id": result["id"],
                    "content": result["document"],
                    "metadata": result["metadata"],
                    "distance": result["distance"],
                }
                documents.append(doc)
            
            # Cache the retrieved documents
            self.session_cache.add_documents(documents)
            self.session_cache.metadata["retrieval_query"] = query
            self.session_cache.metadata["top_k"] = k
            
            logger.info(
                f"[RAG] Retrieved and cached {len(documents)} documents "
                f"in {query_time_ms:.2f}ms"
            )
            
            return documents, query_time_ms
            
        except Exception as e:
            logger.error(f"Error retrieving documents: {e}", exc_info=True)
            query_time_ms = (time.time() - start_time) * 1000
            return [], query_time_ms
    
    def _get_cached_documents(self) -> tuple[List[Dict[str, Any]], float]:
        """
        Get documents from session cache (CAG path).
        
        This is called on SUBSEQUENT queries in a session.
        
        Returns:
            Tuple of (cached documents, access time)
        """
        import time
        
        start_time = time.time()
        
        logger.info(
            f"[CAG] Using cached documents from session "
            f"({len(self.session_cache.documents)} docs)"
        )
        
        # Increment query counter
        self.session_cache.increment_query_count()
        
        access_time_ms = (time.time() - start_time) * 1000
        
        return self.session_cache.documents, access_time_ms
    
    def _format_context(self, documents: List[Dict[str, Any]]) -> str:
        """
        Format documents into context string.
        
        Args:
            documents: Documents to format
            
        Returns:
            Formatted context string
        """
        if not documents:
            return "No billing documentation available."
        
        context_parts = []
        
        for i, doc in enumerate(documents, 1):
            doc_type = doc["metadata"].get("document_type", "billing-doc")
            doc_name = doc_type.replace("-", " ").title()
            
            context_parts.append(
                f"--- {doc_name} ---\n{doc['content']}\n"
            )
        
        return "\n".join(context_parts)
    
    def _extract_sources(
        self,
        answer: str,
        documents: List[Dict[str, Any]]
    ) -> List[str]:
        """
        Extract source citations from answer and documents.
        
        Args:
            answer: Generated answer
            documents: Documents used
            
        Returns:
            List of source names
        """
        sources = []
        
        for doc in documents:
            doc_type = doc["metadata"].get("document_type", "")
            doc_name = doc_type.replace("-", " ").title()
            
            # Check if document is referenced in answer
            if doc_name.lower() in answer.lower():
                if doc_name not in sources:
                    sources.append(doc_name)
        
        # If no explicit citations, include top documents
        if not sources and documents:
            for doc in documents[:3]:
                doc_type = doc["metadata"].get("document_type", "billing-doc")
                doc_name = doc_type.replace("-", " ").title()
                if doc_name not in sources:
                    sources.append(doc_name)
        
        return sources
    
    def _calculate_confidence(
        self,
        documents: List[Dict[str, Any]],
        from_cache: bool
    ) -> float:
        """
        Calculate confidence score.
        
        Args:
            documents: Documents used
            from_cache: Whether from cache
            
        Returns:
            Confidence score (0.0-1.0)
        """
        if not documents:
            return 0.0
        
        # For cached docs, confidence is high (verified relevant from first query)
        if from_cache:
            return 0.95
        
        # For RAG, calculate from distances
        distances = [doc.get("distance", 1.0) for doc in documents]
        avg_distance = sum(distances) / len(distances)
        
        # Convert distance to confidence (lower distance = higher confidence)
        confidence = 0.5 + (0.5 * (1.0 / (1.0 + avg_distance)))
        
        return min(confidence, 1.0)
    
    def answer_question(
        self,
        question: str,
        force_retrieval: bool = False
    ) -> BillingResponse:
        """
        Answer a billing question using Hybrid RAG/CAG.
        
        Strategy:
        - First query OR force_retrieval=True: RAG (retrieve + cache)
        - Subsequent queries: CAG (use cache)
        
        Args:
            question: User's billing question
            force_retrieval: Force RAG retrieval even if cache exists
            
        Returns:
            BillingResponse with answer and metadata
        """
        logger.info(f"Answering billing question: {question[:100]}...")
        
        try:
            # Determine strategy: RAG or CAG
            if self.session_cache.is_empty() or force_retrieval:
                # RAG Path: First query or forced retrieval
                strategy_used = "rag"
                from_cache = False
                
                if force_retrieval and not self.session_cache.is_empty():
                    logger.info("[HYBRID] Forcing fresh retrieval (clearing cache)")
                    self.session_cache = SessionCache()
                
                documents, query_time_ms = self._retrieve_and_cache_documents(question)
            else:
                # CAG Path: Use cached documents
                strategy_used = "cag"
                from_cache = True
                documents, query_time_ms = self._get_cached_documents()
            
            if not documents:
                logger.warning("No documents available")
                return BillingResponse(
                    answer="I apologize, but I couldn't find relevant billing documentation for your question. Could you rephrase or contact billing support?",
                    sources=[],
                    strategy_used=strategy_used,
                    from_cache=from_cache,
                    retrieved_count=0,
                    confidence=0.0,
                    query_time_ms=query_time_ms,
                )
            
            # Format context
            context = self._format_context(documents)
            
            # Generate answer
            answer = self.chain.invoke({
                "context": context,
                "question": question,
            })
            
            # Extract sources and calculate confidence
            sources = self._extract_sources(answer, documents)
            confidence = self._calculate_confidence(documents, from_cache)
            
            # Create response
            response = BillingResponse(
                answer=answer,
                sources=sources,
                strategy_used=strategy_used,
                from_cache=from_cache,
                retrieved_count=len(documents),
                confidence=confidence,
                query_time_ms=query_time_ms,
            )
            
            logger.info(
                f"[{strategy_used.upper()}] Generated billing response with "
                f"{len(sources)} sources (confidence={confidence:.2f}, "
                f"time={query_time_ms:.2f}ms, from_cache={from_cache})"
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating billing response: {e}", exc_info=True)
            
            return BillingResponse(
                answer=f"I apologize, but I encountered an error: {str(e)}",
                sources=[],
                strategy_used="error",
                from_cache=False,
                retrieved_count=0,
                confidence=0.0,
                query_time_ms=0.0,
            )
    
    def clear_cache(self) -> None:
        """Clear the session cache."""
        logger.info(f"Clearing session cache (had {len(self.session_cache.documents)} docs)")
        self.session_cache = SessionCache()
    
    def get_cache_info(self) -> Dict[str, Any]:
        """
        Get information about the session cache.
        
        Returns:
            Cache statistics
        """
        return {
            "session_id": self.session_id,
            "cache_status": "empty" if self.session_cache.is_empty() else "active",
            **self.session_cache.to_dict(),
        }
    
    def get_agent_info(self) -> Dict[str, Any]:
        """
        Get agent configuration information.
        
        Returns:
            Agent metadata
        """
        return {
            "agent_type": "billing_support",
            "strategy": "hybrid_rag_cag",
            "model": self.model,
            "top_k": self.top_k,
            "session_id": self.session_id,
            "cache_active": not self.session_cache.is_empty(),
        }


def create_billing_agent(
    vector_store: VectorStore,
    openai_api_key: str,
    model: str = "gpt-3.5-turbo",
    top_k: int = 5,
    session_id: Optional[str] = None,
) -> BillingAgent:
    """
    Factory function to create a BillingAgent.
    
    Args:
        vector_store: VectorStore instance
        openai_api_key: OpenAI API key
        model: OpenAI model
        top_k: Number of documents to retrieve
        session_id: Session identifier
        
    Returns:
        Initialized BillingAgent
    """
    return BillingAgent(
        vector_store=vector_store,
        openai_api_key=openai_api_key,
        model=model,
        top_k=top_k,
        session_id=session_id,
    )


