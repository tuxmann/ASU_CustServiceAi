"""
LangGraph Orchestrator Agent

Routes customer service queries to specialized agents (Billing, Technical, Policy)
using AWS Bedrock for cost-effective classification.
"""

import json
import logging
from dataclasses import dataclass, field
from typing import Annotated, Any, Dict, List, Literal, Optional, TypedDict
from datetime import datetime

import boto3
from langchain_aws import ChatBedrock
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages

# Import specialized agents (Story 3.5)
from .policy_agent import PolicyAgent
from .technical_agent import TechnicalAgent
from .billing_agent import BillingAgent
from ..ingestion.vector_store import VectorStore

logger = logging.getLogger(__name__)


# Type definitions for agent domains
AgentDomain = Literal["billing", "technical", "policy"]


class AgentState(TypedDict):
    """
    State schema for the orchestrator graph.
    
    Attributes:
        user_message: Current user query
        conversation_history: List of messages with add_messages reducer
        selected_agent: Agent domain selected for routing
        agent_response: Response from the selected agent
        routing_rationale: Explanation for routing decision
        routing_confidence: Confidence score (0.0-1.0)
        metadata: Additional routing metadata
    """
    user_message: str
    conversation_history: Annotated[List[Dict[str, str]], add_messages]
    selected_agent: Optional[AgentDomain]
    agent_response: Optional[str]
    routing_rationale: Optional[str]
    routing_confidence: Optional[float]
    metadata: Dict[str, Any]


@dataclass
class RoutingDecision:
    """
    Represents a routing decision made by the orchestrator.
    
    Attributes:
        agent: Selected agent domain
        confidence: Confidence score (0.0-1.0)
        rationale: Explanation for the decision
        timestamp: When the decision was made
    """
    agent: AgentDomain
    confidence: float
    rationale: str
    timestamp: datetime = field(default_factory=lambda: datetime.now())
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for logging/serialization."""
        return {
            "agent": self.agent,
            "confidence": self.confidence,
            "rationale": self.rationale,
            "timestamp": self.timestamp.isoformat(),
        }


class OrchestratorAgent:
    """
    LangGraph-based orchestrator that routes queries to specialized agents.
    
    Uses AWS Bedrock (Nova Lite/Micro or Claude Haiku) for cost-effective
    query classification.
    """
    
    def __init__(
        self,
        aws_region: str = "us-east-1",
        model_id: str = "amazon.nova-micro-v1:0",
        aws_access_key_id: Optional[str] = None,
        aws_secret_access_key: Optional[str] = None,
        aws_session_token: Optional[str] = None,
        aws_bearer_token: Optional[str] = None,
        vector_store: Optional[VectorStore] = None,
        openai_api_key: Optional[str] = None,
        session_id: Optional[str] = None,
    ):
        """
        Initialize the orchestrator agent.
        
        Args:
            aws_region: AWS region for Bedrock
            model_id: Bedrock model ID (nova-micro, nova-lite, or claude-haiku)
            aws_access_key_id: AWS access key (optional, uses default credentials if None)
            aws_secret_access_key: AWS secret key (optional, uses default credentials if None)
            aws_session_token: AWS session token for short-term credentials (optional)
            aws_bearer_token: AWS Bedrock API key/bearer token (optional)
            vector_store: VectorStore for specialized agents (Story 3.5)
            openai_api_key: OpenAI API key for specialized agents (Story 3.5)
            session_id: Session ID for conversation context (Story 3.5)
        """
        self.aws_region = aws_region
        self.model_id = model_id
        self.vector_store = vector_store
        self.openai_api_key = openai_api_key
        self.session_id = session_id or "default"
        
        # Initialize specialized agents if dependencies provided (Story 3.5)
        self.policy_agent: Optional[PolicyAgent] = None
        self.technical_agent: Optional[TechnicalAgent] = None
        self.billing_agent: Optional[BillingAgent] = None
        
        if vector_store and openai_api_key:
            self._initialize_specialized_agents()
        
        # Initialize AWS Bedrock client
        bedrock_kwargs = {"region_name": aws_region}
        
        # Use standard credentials if provided
        if aws_access_key_id and aws_secret_access_key:
            bedrock_kwargs["aws_access_key_id"] = aws_access_key_id
            bedrock_kwargs["aws_secret_access_key"] = aws_secret_access_key
            # Add session token for short-term credentials
            if aws_session_token:
                bedrock_kwargs["aws_session_token"] = aws_session_token
        # Otherwise, boto3 will use default credentials or bearer token from environment
        
        self.bedrock_runtime = boto3.client("bedrock-runtime", **bedrock_kwargs)
        
        # Initialize LangChain ChatBedrock
        self.llm = ChatBedrock(
            client=self.bedrock_runtime,
            model_id=model_id,
            model_kwargs={
                "temperature": 0.0,  # Deterministic routing
                "max_tokens": 500,
            }
        )
        
        # Build the state graph
        self.graph = self._build_graph()
        self.app = self.graph.compile()
        
        logger.info(
            f"OrchestratorAgent initialized with model={model_id}, region={aws_region}, "
            f"agents_enabled={self.policy_agent is not None}"
        )
    
    def _initialize_specialized_agents(self) -> None:
        """
        Initialize the specialized agents (Story 3.5).
        
        Creates instances of PolicyAgent, TechnicalAgent, and BillingAgent.
        """
        logger.info("Initializing specialized agents...")
        
        try:
            # Policy Agent (Pure CAG)
            self.policy_agent = PolicyAgent(
                vector_store=self.vector_store,
                openai_api_key=self.openai_api_key,
                session_id=self.session_id,
            )
            
            # Technical Agent (Pure RAG)
            self.technical_agent = TechnicalAgent(
                vector_store=self.vector_store,
                openai_api_key=self.openai_api_key,
            )
            
            # Billing Agent (Hybrid RAG/CAG)
            self.billing_agent = BillingAgent(
                vector_store=self.vector_store,
                openai_api_key=self.openai_api_key,
                session_id=self.session_id,
            )
            
            logger.info("✓ All specialized agents initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing specialized agents: {e}", exc_info=True)
            raise
    
    def _build_graph(self) -> StateGraph:
        """
        Build the LangGraph state graph.
        
        Graph structure:
            START → analyze_query → route_to_agent → execute_agent → END
        
        Returns:
            Compiled StateGraph
        """
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("analyze_query", self._analyze_query_node)
        workflow.add_node("route_to_agent", self._route_to_agent_node)
        workflow.add_node("execute_agent", self._execute_agent_node)
        
        # Add edges
        workflow.set_entry_point("analyze_query")
        workflow.add_edge("analyze_query", "route_to_agent")
        workflow.add_edge("route_to_agent", "execute_agent")
        workflow.add_edge("execute_agent", END)
        
        return workflow
    
    def _analyze_query_node(self, state: AgentState) -> AgentState:
        """
        Analyze the user query to prepare for routing.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state with analysis metadata
        """
        user_message = state["user_message"]
        
        logger.info(f"Analyzing query: {user_message[:100]}...")
        
        # Add analysis metadata
        state["metadata"] = {
            "query_length": len(user_message),
            "timestamp": datetime.now().isoformat(),
        }
        
        return state
    
    def _route_to_agent_node(self, state: AgentState) -> AgentState:
        """
        Route the query to the appropriate agent using AWS Bedrock.
        
        Uses a structured prompt to classify queries into:
        - billing: Payment, pricing, invoices, subscriptions
        - technical: API, SDK, troubleshooting, integration
        - policy: Terms, privacy, refunds, compliance
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state with routing decision
        """
        user_message = state["user_message"]
        
        # Construct routing prompt
        routing_prompt = self._create_routing_prompt(user_message)
        
        try:
            # Call Bedrock for classification
            response = self.llm.invoke(routing_prompt)
            routing_result = self._parse_routing_response(response.content)
            
            # Update state with routing decision
            state["selected_agent"] = routing_result.agent
            state["routing_confidence"] = routing_result.confidence
            state["routing_rationale"] = routing_result.rationale
            
            # Log routing decision
            logger.info(
                f"Routed to {routing_result.agent} "
                f"(confidence={routing_result.confidence:.2f}): "
                f"{routing_result.rationale}"
            )
            
            # Add routing metadata
            state["metadata"]["routing"] = routing_result.to_dict()
            
        except Exception as e:
            logger.error(f"Routing error: {e}", exc_info=True)
            # Default to technical agent on error
            state["selected_agent"] = "technical"
            state["routing_confidence"] = 0.5
            state["routing_rationale"] = f"Defaulted to technical due to routing error: {str(e)}"
        
        return state
    
    def _execute_agent_node(self, state: AgentState) -> AgentState:
        """
        Execute the selected agent (Story 3.5: Full Integration).
        
        Routes to the appropriate specialized agent based on routing decision.
        
        Args:
            state: Current agent state
            
        Returns:
            Updated state with agent response
        """
        selected_agent = state["selected_agent"]
        user_message = state["user_message"]
        
        logger.info(f"Executing {selected_agent} agent for query")
        
        # Check if specialized agents are initialized
        if not self.policy_agent:
            # Fallback to placeholder if agents not initialized
            logger.warning("Specialized agents not initialized, using placeholder")
            state["agent_response"] = (
                f"[Placeholder] {selected_agent.title()} agent would handle: "
                f"{user_message[:100]}..."
            )
        else:
            # Route to appropriate specialized agent (Story 3.5)
            try:
                if selected_agent == "policy":
                    response = self.policy_agent.answer_question(user_message)
                    state["agent_response"] = response.answer
                    state["metadata"]["agent_sources"] = response.sources
                    state["metadata"]["agent_confidence"] = response.confidence
                    state["metadata"]["agent_strategy"] = "cag"
                    
                elif selected_agent == "technical":
                    response = self.technical_agent.answer_question(user_message)
                    state["agent_response"] = response.answer
                    state["metadata"]["agent_sources"] = response.sources
                    state["metadata"]["agent_confidence"] = response.confidence
                    state["metadata"]["agent_strategy"] = "rag"
                    state["metadata"]["agent_retrieval_ms"] = response.query_time_ms
                    
                elif selected_agent == "billing":
                    response = self.billing_agent.answer_question(user_message)
                    state["agent_response"] = response.answer
                    state["metadata"]["agent_sources"] = response.sources
                    state["metadata"]["agent_confidence"] = response.confidence
                    state["metadata"]["agent_strategy"] = response.strategy_used
                    state["metadata"]["agent_from_cache"] = response.from_cache
                    state["metadata"]["agent_retrieval_ms"] = response.query_time_ms
                    
                else:
                    logger.error(f"Unknown agent: {selected_agent}")
                    state["agent_response"] = "I apologize, but I encountered an error routing your query."
                    
                logger.info(
                    f"Agent {selected_agent} responded successfully "
                    f"(strategy={state['metadata'].get('agent_strategy', 'unknown')})"
                )
                
            except Exception as e:
                logger.error(f"Error executing {selected_agent} agent: {e}", exc_info=True)
                state["agent_response"] = (
                    f"I apologize, but I encountered an error processing your question. "
                    f"Please try rephrasing or contact support."
                )
        
        # Update conversation history
        if "conversation_history" not in state:
            state["conversation_history"] = []
        
        state["conversation_history"].append({
            "role": "user",
            "content": user_message,
        })
        state["conversation_history"].append({
            "role": "assistant",
            "content": state["agent_response"],
            "agent": selected_agent,
            "sources": state["metadata"].get("agent_sources", []),
        })
        
        return state
    
    def _create_routing_prompt(self, user_message: str) -> str:
        """
        Create the routing classification prompt.
        
        Args:
            user_message: User's query
            
        Returns:
            Formatted prompt for Bedrock
        """
        prompt = f"""You are a customer service query router. Classify the following customer query into exactly one category.

Categories:
- billing: Questions about payments, pricing plans, invoices, subscriptions, charges, refunds (as transactions)
- technical: Questions about APIs, SDKs, integrations, troubleshooting, errors, setup, webhooks
- policy: Questions about terms of service, privacy policy, refund policy, data retention, compliance

User Query: "{user_message}"

Respond in this exact JSON format:
{{
    "agent": "billing" | "technical" | "policy",
    "confidence": 0.0-1.0,
    "rationale": "Brief explanation of why this category was chosen"
}}

Response:"""
        
        return prompt
    
    def _parse_routing_response(self, response: str) -> RoutingDecision:
        """
        Parse the Bedrock routing response.
        
        Args:
            response: Raw response from Bedrock
            
        Returns:
            RoutingDecision object
            
        Raises:
            ValueError: If response cannot be parsed
        """
        try:
            # Try to extract JSON from the response
            response = response.strip()
            
            # Handle markdown code blocks
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                response = response.split("```")[1].split("```")[0].strip()
            
            # Parse JSON
            data = json.loads(response)
            
            # Validate agent domain
            agent = data["agent"].lower()
            if agent not in ["billing", "technical", "policy"]:
                raise ValueError(f"Invalid agent domain: {agent}")
            
            # Validate confidence
            confidence = float(data["confidence"])
            if not 0.0 <= confidence <= 1.0:
                raise ValueError(f"Invalid confidence: {confidence}")
            
            return RoutingDecision(
                agent=agent,  # type: ignore
                confidence=confidence,
                rationale=data["rationale"],
            )
            
        except (json.JSONDecodeError, KeyError, ValueError) as e:
            logger.warning(f"Failed to parse routing response: {e}")
            logger.debug(f"Raw response: {response}")
            
            # Fallback: keyword-based classification
            return self._fallback_classification(response)
    
    def _fallback_classification(self, query: str) -> RoutingDecision:
        """
        Fallback classification using keyword matching.
        
        Args:
            query: User query or response text
            
        Returns:
            RoutingDecision based on keywords
        """
        query_lower = query.lower()
        
        # Keyword sets for each domain
        billing_keywords = [
            "price", "pricing", "pay", "payment", "invoice", "bill", 
            "subscription", "charge", "cost", "plan", "upgrade", "downgrade"
        ]
        technical_keywords = [
            "api", "sdk", "error", "bug", "integration", "webhook", 
            "timeout", "authentication", "token", "code", "troubleshoot"
        ]
        policy_keywords = [
            "terms", "service", "privacy", "policy", "refund", "cancel",
            "data", "retention", "compliance", "gdpr", "agreement"
        ]
        
        # Count keyword matches
        billing_score = sum(1 for kw in billing_keywords if kw in query_lower)
        technical_score = sum(1 for kw in technical_keywords if kw in query_lower)
        policy_score = sum(1 for kw in policy_keywords if kw in query_lower)
        
        # Determine best match
        scores = {
            "billing": billing_score,
            "technical": technical_score,
            "policy": policy_score,
        }
        
        max_score = max(scores.values())
        if max_score == 0:
            # Default to technical if no keywords match
            return RoutingDecision(
                agent="technical",
                confidence=0.3,
                rationale="No clear keywords detected, defaulting to technical support"
            )
        
        selected_agent = max(scores, key=scores.get)  # type: ignore
        confidence = min(0.5 + (max_score * 0.1), 0.9)  # Cap at 0.9 for fallback
        
        return RoutingDecision(
            agent=selected_agent,  # type: ignore
            confidence=confidence,
            rationale=f"Keyword-based classification (fallback): {max_score} keywords matched"
        )
    
    def route_query(
        self,
        user_message: str,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Route a user query to the appropriate agent.
        
        This is the main entry point for the orchestrator.
        
        Args:
            user_message: User's query
            conversation_history: Optional conversation history
            
        Returns:
            Dictionary containing:
                - selected_agent: Agent domain
                - confidence: Confidence score
                - rationale: Routing rationale
                - response: Agent response (placeholder for now)
                - metadata: Additional routing information
        """
        # Initialize state
        initial_state: AgentState = {
            "user_message": user_message,
            "conversation_history": conversation_history or [],
            "selected_agent": None,
            "agent_response": None,
            "routing_rationale": None,
            "routing_confidence": None,
            "metadata": {},
        }
        
        # Run the graph
        final_state = self.app.invoke(initial_state)
        
        # Return routing result
        return {
            "selected_agent": final_state["selected_agent"],
            "confidence": final_state["routing_confidence"],
            "rationale": final_state["routing_rationale"],
            "response": final_state["agent_response"],
            "metadata": final_state["metadata"],
        }


def create_orchestrator(
    aws_region: str = "us-east-1",
    model_id: str = "amazon.nova-micro-v1:0",
    aws_access_key_id: Optional[str] = None,
    aws_secret_access_key: Optional[str] = None,
    aws_session_token: Optional[str] = None,
    aws_bearer_token: Optional[str] = None,
    vector_store: Optional[VectorStore] = None,
    openai_api_key: Optional[str] = None,
    session_id: Optional[str] = None,
) -> OrchestratorAgent:
    """
    Factory function to create an OrchestratorAgent.
    
    Args:
        aws_region: AWS region for Bedrock
        model_id: Bedrock model ID
        aws_access_key_id: AWS access key (optional)
        aws_secret_access_key: AWS secret key (optional)
        aws_session_token: AWS session token for short-term credentials (optional)
        aws_bearer_token: AWS Bedrock API key/bearer token (optional)
        vector_store: VectorStore for specialized agents (Story 3.5)
        openai_api_key: OpenAI API key for specialized agents (Story 3.5)
        session_id: Session ID for conversation context (Story 3.5)
        
    Returns:
        Initialized OrchestratorAgent with full agent integration
    """
    return OrchestratorAgent(
        aws_region=aws_region,
        model_id=model_id,
        aws_access_key_id=aws_access_key_id,
        aws_secret_access_key=aws_secret_access_key,
        aws_session_token=aws_session_token,
        aws_bearer_token=aws_bearer_token,
        vector_store=vector_store,
        openai_api_key=openai_api_key,
        session_id=session_id,
    )

