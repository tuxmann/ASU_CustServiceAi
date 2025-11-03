"""
Technical Support Agent - Pure RAG Strategy

This agent uses Retrieval-Augmented Generation (RAG) where technical documents
are retrieved fresh from ChromaDB for EVERY user query. No caching occurs.

This provides:
- Always up-to-date information (queries DB per request)
- Best for frequently updated technical documentation
- Dynamic context based on the specific question
- Lower memory footprint
"""

import logging
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

from ..ingestion.vector_store import VectorStore
from ..ingestion.embedder import EmbeddingGenerator

logger = logging.getLogger(__name__)


@dataclass
class RetrievedDocument:
    """
    Represents a document retrieved from ChromaDB.
    
    Attributes:
        document_id: Unique identifier
        content: Document text content
        metadata: Document metadata
        distance: Similarity distance (lower = more similar)
        score: Similarity score (higher = more similar)
    """
    document_id: str
    content: str
    metadata: Dict[str, Any]
    distance: float
    score: float = field(default=0.0)
    
    def __post_init__(self):
        """Calculate score from distance (inverse relationship)."""
        # Convert distance to score: lower distance = higher score
        self.score = 1.0 / (1.0 + self.distance) if self.distance >= 0 else 0.0
    
    def get_source_reference(self) -> str:
        """Get a citation-friendly reference to this document."""
        doc_type = self.metadata.get("document_type", "technical-doc")
        # Convert "api-authentication" to "API Authentication Guide"
        doc_name = doc_type.replace("-", " ").title()
        if not doc_name.endswith("Guide"):
            doc_name += " Guide"
        return doc_name


@dataclass
class TechnicalResponse:
    """
    Response from the Technical Agent.
    
    Attributes:
        answer: Generated answer to the user's question
        sources: List of source documents retrieved
        retrieved_count: Number of documents retrieved
        confidence: Confidence in the response (based on retrieval scores)
        query_time_ms: Time taken for retrieval (milliseconds)
    """
    answer: str
    sources: List[str] = field(default_factory=list)
    retrieved_count: int = 0
    confidence: float = 0.0
    query_time_ms: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "answer": self.answer,
            "sources": self.sources,
            "retrieved_count": self.retrieved_count,
            "confidence": self.confidence,
            "query_time_ms": self.query_time_ms,
        }


class TechnicalAgent:
    """
    Technical Support Agent using Pure RAG strategy.
    
    This agent:
    1. Takes a user question
    2. Generates query embedding
    3. Retrieves top-k most similar documents from ChromaDB
    4. Uses retrieved docs as context for LLM
    5. Returns answer with source citations
    
    NO CACHING - fresh retrieval for every query!
    
    Ideal for: Dynamic documentation that changes frequently
    """
    
    def __init__(
        self,
        vector_store: VectorStore,
        openai_api_key: str,
        model: str = "gpt-3.5-turbo",
        temperature: float = 0.3,
        top_k: int = 5,
    ):
        """
        Initialize the Technical Agent.
        
        Args:
            vector_store: VectorStore instance for retrieval
            openai_api_key: OpenAI API key
            model: OpenAI model to use (gpt-3.5-turbo or gpt-4)
            temperature: Temperature for response generation (0.3 for focused)
            top_k: Number of documents to retrieve (3-5 recommended)
        """
        self.vector_store = vector_store
        self.openai_api_key = openai_api_key
        self.model = model
        self.top_k = top_k
        
        # Initialize OpenAI LLM
        self.llm = ChatOpenAI(
            api_key=openai_api_key,
            model=model,
            temperature=temperature,
        )
        
        # Initialize embedding generator for query embeddings
        self.embedding_generator = EmbeddingGenerator(
            api_key=openai_api_key,
            model="text-embedding-ada-002",
        )
        
        # Build the RAG chain
        self.chain = self._build_chain()
        
        logger.info(
            f"TechnicalAgent initialized (model={model}, top_k={top_k})"
        )
    
    def _build_chain(self) -> Any:
        """
        Build the LangChain RAG chain.
        
        Chain structure:
            query → retrieve docs → format context → prompt → LLM → parser
        
        Returns:
            Compiled RAG chain
        """
        # Define the prompt template
        template = """You are a Technical Support Assistant. You help users with technical issues, API usage, and integration questions.

Your role:
- Provide accurate technical information based on the documentation provided
- Reference specific documents when answering
- Include code examples when relevant
- Be clear and precise
- If the information is not in the provided documents, say so

Retrieved Technical Documentation:
{context}

User Question: {question}

Instructions:
1. Answer the question based on the retrieved documentation above
2. Include specific references (e.g., "Based on the API Authentication Guide...")
3. Provide code examples if relevant
4. If the information is not in the retrieved docs, say "I don't have that information in the current documentation"
5. Be precise and technical

Answer:"""
        
        prompt = ChatPromptTemplate.from_template(template)
        
        # Build the chain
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
    
    def _retrieve_documents(
        self,
        query: str,
        top_k: Optional[int] = None
    ) -> tuple[List[RetrievedDocument], float]:
        """
        Retrieve relevant documents from ChromaDB.
        
        This is the core RAG retrieval step - happens for EVERY query.
        
        Args:
            query: User's question
            top_k: Number of documents to retrieve (uses self.top_k if None)
            
        Returns:
            Tuple of (retrieved documents, query time in ms)
        """
        import time
        
        k = top_k or self.top_k
        
        logger.info(f"Retrieving top-{k} documents for query: {query[:100]}...")
        
        start_time = time.time()
        
        try:
            # Generate query embedding
            query_embedding = self.embedding_generator.generate_embedding_for_query(query)
            
            # Search technical_docs collection
            results = self.vector_store.search(
                query=query,
                agent_domain="technical",
                n_results=k,
                query_embedding=query_embedding,
            )
            
            query_time_ms = (time.time() - start_time) * 1000
            
            # Convert to RetrievedDocument objects
            retrieved_docs = []
            for result in results["results"]:
                doc = RetrievedDocument(
                    document_id=result["id"],
                    content=result["document"],
                    metadata=result["metadata"],
                    distance=result["distance"],
                )
                retrieved_docs.append(doc)
            
            logger.info(
                f"Retrieved {len(retrieved_docs)} documents in {query_time_ms:.2f}ms"
            )
            
            return retrieved_docs, query_time_ms
            
        except Exception as e:
            logger.error(f"Error retrieving documents: {e}", exc_info=True)
            query_time_ms = (time.time() - start_time) * 1000
            return [], query_time_ms
    
    def _format_retrieved_context(self, documents: List[RetrievedDocument]) -> str:
        """
        Format retrieved documents into context string.
        
        Args:
            documents: Retrieved documents
            
        Returns:
            Formatted context string
        """
        if not documents:
            return "No relevant documentation found."
        
        context_parts = []
        
        for i, doc in enumerate(documents, 1):
            doc_ref = doc.get_source_reference()
            context_parts.append(
                f"--- Document {i}: {doc_ref} (relevance: {doc.score:.2f}) ---\n"
                f"{doc.content}\n"
            )
        
        return "\n".join(context_parts)
    
    def _extract_sources(
        self,
        answer: str,
        retrieved_docs: List[RetrievedDocument]
    ) -> List[str]:
        """
        Extract source citations from the answer and retrieved docs.
        
        Args:
            answer: Generated answer
            retrieved_docs: Documents that were retrieved
            
        Returns:
            List of source document names
        """
        sources = []
        
        # Check which retrieved documents are referenced in the answer
        for doc in retrieved_docs:
            doc_ref = doc.get_source_reference()
            # Check if the document name or type appears in the answer
            if (doc_ref.lower() in answer.lower() or 
                doc.metadata.get("document_type", "").replace("-", " ") in answer.lower()):
                if doc_ref not in sources:
                    sources.append(doc_ref)
        
        # If no explicit citations, include top retrieved docs
        if not sources and retrieved_docs:
            sources = [doc.get_source_reference() for doc in retrieved_docs[:3]]
        
        return sources
    
    def _calculate_confidence(self, retrieved_docs: List[RetrievedDocument]) -> float:
        """
        Calculate confidence based on retrieval scores.
        
        Args:
            retrieved_docs: Retrieved documents
            
        Returns:
            Confidence score (0.0-1.0)
        """
        if not retrieved_docs:
            return 0.0
        
        # Use average score of top 3 documents
        top_scores = [doc.score for doc in retrieved_docs[:3]]
        avg_score = sum(top_scores) / len(top_scores)
        
        # Normalize to 0.5-1.0 range for good retrievals
        confidence = 0.5 + (avg_score * 0.5)
        
        return min(confidence, 1.0)
    
    def answer_question(
        self,
        question: str,
        top_k: Optional[int] = None
    ) -> TechnicalResponse:
        """
        Answer a technical question using RAG.
        
        This is the main entry point. It:
        1. Retrieves relevant docs from ChromaDB (EVERY TIME!)
        2. Uses retrieved docs as context for LLM
        3. Returns answer with citations
        
        Args:
            question: User's technical question
            top_k: Optional override for number of docs to retrieve
            
        Returns:
            TechnicalResponse with answer and metadata
        """
        logger.info(f"Answering technical question: {question[:100]}...")
        
        try:
            # Step 1: Retrieve documents (FRESH RETRIEVAL - Pure RAG!)
            retrieved_docs, query_time_ms = self._retrieve_documents(question, top_k)
            
            if not retrieved_docs:
                logger.warning("No documents retrieved for query")
                return TechnicalResponse(
                    answer="I apologize, but I couldn't find relevant technical documentation for your question. Could you rephrase or provide more details?",
                    sources=[],
                    retrieved_count=0,
                    confidence=0.0,
                    query_time_ms=query_time_ms,
                )
            
            # Step 2: Format context from retrieved docs
            context = self._format_retrieved_context(retrieved_docs)
            
            # Step 3: Generate answer using LLM
            answer = self.chain.invoke({
                "context": context,
                "question": question,
            })
            
            # Step 4: Extract sources and calculate confidence
            sources = self._extract_sources(answer, retrieved_docs)
            confidence = self._calculate_confidence(retrieved_docs)
            
            # Create response
            response = TechnicalResponse(
                answer=answer,
                sources=sources,
                retrieved_count=len(retrieved_docs),
                confidence=confidence,
                query_time_ms=query_time_ms,
            )
            
            logger.info(
                f"Generated technical response with {len(sources)} sources "
                f"(confidence={confidence:.2f}, retrieval={query_time_ms:.2f}ms)"
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error generating technical response: {e}", exc_info=True)
            
            # Return error response
            return TechnicalResponse(
                answer=f"I apologize, but I encountered an error processing your question: {str(e)}",
                sources=[],
                retrieved_count=0,
                confidence=0.0,
                query_time_ms=0.0,
            )
    
    def get_agent_info(self) -> Dict[str, Any]:
        """
        Get information about the agent configuration.
        
        Returns:
            Dictionary with agent metadata
        """
        return {
            "agent_type": "technical_support",
            "strategy": "pure_rag",
            "model": self.model,
            "top_k": self.top_k,
            "caching": False,  # No caching in Pure RAG!
        }


def create_technical_agent(
    vector_store: VectorStore,
    openai_api_key: str,
    model: str = "gpt-3.5-turbo",
    top_k: int = 5,
) -> TechnicalAgent:
    """
    Factory function to create a TechnicalAgent.
    
    Args:
        vector_store: VectorStore instance
        openai_api_key: OpenAI API key
        model: OpenAI model to use
        top_k: Number of documents to retrieve
        
    Returns:
        Initialized TechnicalAgent
    """
    return TechnicalAgent(
        vector_store=vector_store,
        openai_api_key=openai_api_key,
        model=model,
        top_k=top_k,
    )


