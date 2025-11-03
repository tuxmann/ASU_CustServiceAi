"""
Policy & Compliance Agent - Pure CAG Strategy

This agent uses Cached-Augmented Generation (CAG) where policy documents
are loaded once on initialization and cached in memory for the session.
No retrieval happens per query - all context comes from the cached documents.

This provides:
- Fast, consistent responses (no database queries per request)
- Predictable latency
- Ideal for static policy documents that don't change frequently
"""

import logging
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from pathlib import Path

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

from ..ingestion.vector_store import VectorStore

logger = logging.getLogger(__name__)


@dataclass
class CachedDocument:
    """
    Represents a cached policy document.
    
    Attributes:
        document_id: Unique identifier
        content: Document text content
        metadata: Document metadata (filename, type, etc.)
        source: Original source file path
    """
    document_id: str
    content: str
    metadata: Dict[str, Any]
    source: str
    
    def get_section_reference(self) -> str:
        """Get a citation-friendly reference to this document."""
        doc_type = self.metadata.get("document_type", "policy")
        # Convert "refund-policy" to "Refund Policy"
        doc_name = doc_type.replace("-", " ").title()
        return doc_name


@dataclass
class PolicyResponse:
    """
    Response from the Policy Agent.
    
    Attributes:
        answer: Generated answer to the user's question
        sources: List of source documents used (for citations)
        confidence: Confidence in the response (0.0-1.0)
        cached_docs_used: Number of cached documents referenced
    """
    answer: str
    sources: List[str] = field(default_factory=list)
    confidence: float = 1.0
    cached_docs_used: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "answer": self.answer,
            "sources": self.sources,
            "confidence": self.confidence,
            "cached_docs_used": self.cached_docs_used,
        }


class PolicyAgent:
    """
    Policy & Compliance Agent using Pure CAG strategy.
    
    This agent:
    1. Loads all policy documents from ChromaDB on initialization
    2. Caches them in memory for the session
    3. Uses cached documents for all queries (no per-query retrieval)
    4. Provides fast, consistent responses with citations
    
    Ideal for: Static documents like policies, terms, legal content
    """
    
    def __init__(
        self,
        vector_store: VectorStore,
        openai_api_key: str,
        model: str = "gpt-3.5-turbo",
        temperature: float = 0.0,
        session_id: Optional[str] = None,
    ):
        """
        Initialize the Policy Agent.
        
        Args:
            vector_store: VectorStore instance to load documents from
            openai_api_key: OpenAI API key
            model: OpenAI model to use (gpt-3.5-turbo or gpt-4)
            temperature: Temperature for response generation (0.0 for deterministic)
            session_id: Optional session identifier
        """
        self.vector_store = vector_store
        self.session_id = session_id or "default"
        self.model = model
        
        # Initialize OpenAI LLM
        self.llm = ChatOpenAI(
            api_key=openai_api_key,
            model=model,
            temperature=temperature,
        )
        
        # Cache for policy documents (loaded once per session)
        self.cached_documents: List[CachedDocument] = []
        self.cache_loaded = False
        
        # Build the LCEL chain
        self.chain = self._build_chain()
        
        # Load and cache policy documents
        self._load_and_cache_documents()
        
        logger.info(
            f"PolicyAgent initialized with {len(self.cached_documents)} "
            f"cached documents (session={self.session_id}, model={model})"
        )
    
    def _load_and_cache_documents(self) -> None:
        """
        Load all policy documents from ChromaDB and cache in memory.
        
        This happens once on initialization. Subsequent queries use only
        the cached documents (Pure CAG strategy).
        """
        if self.cache_loaded:
            logger.debug("Cache already loaded, skipping")
            return
        
        try:
            # Get policy collection statistics
            stats = self.vector_store.get_collection_stats("policy")
            doc_count = stats["count"]
            
            logger.info(f"Loading {doc_count} policy documents into cache...")
            
            # Retrieve all documents from the policy collection
            collection = self.vector_store.client.get_collection(
                name=f"{self.vector_store.collection_prefix}policy_docs"
            )
            
            # Get all documents (no query, just fetch all)
            results = collection.get(
                include=["documents", "metadatas"]
            )
            
            # Convert to CachedDocument objects
            for i, (doc_id, content, metadata) in enumerate(
                zip(results["ids"], results["documents"], results["metadatas"])
            ):
                cached_doc = CachedDocument(
                    document_id=doc_id,
                    content=content,
                    metadata=metadata,
                    source=metadata.get("source_file", "unknown"),
                )
                self.cached_documents.append(cached_doc)
            
            self.cache_loaded = True
            
            logger.info(
                f"✓ Successfully cached {len(self.cached_documents)} policy documents"
            )
            
        except Exception as e:
            logger.error(f"Error loading policy documents into cache: {e}", exc_info=True)
            raise
    
    def _build_chain(self) -> Any:
        """
        Build the LangChain LCEL chain for response generation.
        
        Chain structure:
            context + question → prompt → LLM → output parser
        
        Returns:
            Compiled LCEL chain
        """
        # Define the prompt template
        template = """You are a Policy & Compliance Assistant. You help users understand our company policies.

Your role:
- Provide accurate information based solely on the policy documents provided
- Cite specific policy sections when answering
- Be clear and concise
- If information is not in the provided documents, say so

Policy Documents:
{context}

User Question: {question}

Instructions:
1. Answer the question based only on the policy documents above
2. Include specific citations (e.g., "According to the Refund Policy, Section X...")
3. If the information is not in the documents, say "I don't have that information in our current policies"
4. Be helpful and clear

Answer:"""
        
        prompt = ChatPromptTemplate.from_template(template)
        
        # Build a simple chain that we can mock easily
        def format_inputs(inputs):
            return {
                "context": inputs["context"],
                "question": inputs["question"]
            }
        
        # Build the chain: prompt → LLM → parser
        chain = (
            format_inputs
            | prompt
            | self.llm
            | StrOutputParser()
        )
        
        return chain
    
    def _format_cached_context(self) -> str:
        """
        Format all cached documents into a context string.
        
        Returns:
            Formatted context string with all cached documents
        """
        context_parts = []
        
        for doc in self.cached_documents:
            doc_ref = doc.get_section_reference()
            context_parts.append(f"=== {doc_ref} ===\n{doc.content}\n")
        
        return "\n".join(context_parts)
    
    def _extract_sources(self, answer: str) -> List[str]:
        """
        Extract source citations from the generated answer.
        
        Args:
            answer: Generated answer text
            
        Returns:
            List of source document names mentioned
        """
        sources = []
        
        # Check which cached documents are referenced in the answer
        for doc in self.cached_documents:
            doc_ref = doc.get_section_reference()
            # Check if the document name appears in the answer
            if doc_ref.lower() in answer.lower():
                if doc_ref not in sources:
                    sources.append(doc_ref)
        
        return sources
    
    def answer_question(self, question: str) -> PolicyResponse:
        """
        Answer a policy-related question using cached documents.
        
        This is the main entry point for the agent. It uses ONLY the
        cached documents loaded during initialization (Pure CAG).
        
        Args:
            question: User's question about policies
            
        Returns:
            PolicyResponse with answer and citations
        """
        if not self.cache_loaded:
            logger.warning("Cache not loaded, loading now...")
            self._load_and_cache_documents()
        
        logger.info(f"Answering policy question: {question[:100]}...")
        
        try:
            # Format all cached documents as context
            context = self._format_cached_context()
            
            # Invoke the chain with context and question
            answer = self.chain.invoke({
                "context": context,
                "question": question,
            })
            
            # Extract sources from the answer
            sources = self._extract_sources(answer)
            
            # Create response
            response = PolicyResponse(
                answer=answer,
                sources=sources,
                confidence=1.0,  # High confidence since using official docs
                cached_docs_used=len(self.cached_documents),
            )
            
            logger.info(
                f"Generated policy response with {len(sources)} source citations"
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating policy response: {e}", exc_info=True)
            
            # Return error response
            return PolicyResponse(
                answer=f"I apologize, but I encountered an error processing your question: {str(e)}",
                sources=[],
                confidence=0.0,
                cached_docs_used=len(self.cached_documents),
            )
    
    def get_cache_info(self) -> Dict[str, Any]:
        """
        Get information about the cached documents.
        
        Returns:
            Dictionary with cache statistics
        """
        return {
            "session_id": self.session_id,
            "cached_documents": len(self.cached_documents),
            "cache_loaded": self.cache_loaded,
            "document_types": list(set(
                doc.metadata.get("document_type", "unknown")
                for doc in self.cached_documents
            )),
            "model": self.model,
        }
    
    def refresh_cache(self) -> None:
        """
        Refresh the document cache by reloading from ChromaDB.
        
        This can be called if policy documents are updated and need
        to be reloaded for this session.
        """
        logger.info("Refreshing policy document cache...")
        self.cached_documents.clear()
        self.cache_loaded = False
        self._load_and_cache_documents()


def create_policy_agent(
    vector_store: VectorStore,
    openai_api_key: str,
    model: str = "gpt-3.5-turbo",
    session_id: Optional[str] = None,
) -> PolicyAgent:
    """
    Factory function to create a PolicyAgent.
    
    Args:
        vector_store: VectorStore instance
        openai_api_key: OpenAI API key
        model: OpenAI model to use
        session_id: Optional session identifier
        
    Returns:
        Initialized PolicyAgent
    """
    return PolicyAgent(
        vector_store=vector_store,
        openai_api_key=openai_api_key,
        model=model,
        session_id=session_id,
    )

