# Epic 3: Backend Agent System

**Epic Goal**: Implement the LangGraph-based orchestrator agent and three specialized worker agents (Billing, Technical, Policy) with their distinct retrieval strategies. This epic delivers the core AI intelligence of the system.


## Story 3.1: LangGraph Orchestrator Agent Foundation

**As a** developer, **I want** a LangGraph orchestrator that routes queries to specialized agents, **so that** customer inquiries are handled by the most appropriate expert.

**Acceptance Criteria:**

1. `packages/backend/src/agents/orchestrator.py` module created
2. LangGraph state graph defined with nodes: `analyze_query`, `route_to_agent`, `execute_agent`
3. State schema includes: `user_message`, `conversation_history`, `selected_agent`, `agent_response`, `routing_rationale`
4. Query analysis node uses AWS Bedrock (Nova Lite/Micro or Claude Haiku) for cost-effective routing decisions
5. Routing logic classifies queries into: `billing`, `technical`, or `policy` based on intent
6. Unit tests verify routing accuracy with sample queries for each domain
7. Orchestrator returns routing decision with confidence score and rationale


## Story 3.2: Policy & Compliance Agent (Pure CAG)

**As a** developer, **I want** a Policy Agent that uses cached static documents, **so that** policy queries receive fast, consistent answers without repeated database lookups.

**Acceptance Criteria:**

1. `packages/backend/src/agents/policy_agent.py` module created
2. Agent loads policy documents from ChromaDB on initialization and caches in memory
3. Query processing uses cached documents only (no RAG retrieval per query)
4. LangChain LCEL chain: prompt template → LLM (OpenAI GPT-4 or GPT-3.5-turbo) → structured output
5. Responses cite specific policy sections (e.g., "According to Terms of Service, Section 3...")
6. Session-based caching: policy documents loaded once per session, reused for all queries
7. Unit tests verify CAG strategy: no ChromaDB queries after initialization
8. Integration test confirms accurate policy responses with source citations


## Story 3.3: Technical Support Agent (Pure RAG)

**As a** developer, **I want** a Technical Agent that retrieves from dynamic documentation, **so that** technical queries access the most relevant and up-to-date information.

**Acceptance Criteria:**

1. `packages/backend/src/agents/technical_agent.py` module created
2. Agent queries ChromaDB `technical_docs` collection for each user query
3. Retrieval: top-k (k=3-5) most similar documents based on semantic search
4. LangChain RAG chain: query → retrieve docs → format context → LLM prompt → response
5. LLM uses OpenAI GPT-4 or GPT-3.5-turbo for response generation
6. Responses reference retrieved documents (e.g., "Based on the troubleshooting guide...")
7. No caching: fresh retrieval for every query to ensure latest information
8. Unit tests verify RAG strategy: ChromaDB queried per request
9. Integration test confirms accurate technical responses with retrieved context


## Story 3.4: Billing Support Agent (Hybrid RAG/CAG)

**As a** developer, **I want** a Billing Agent that combines initial RAG with session caching, **so that** billing queries are accurate on first request and fast on subsequent requests.

**Acceptance Criteria:**

1. `packages/backend/src/agents/billing_agent.py` module created
2. First query in session: perform RAG retrieval from ChromaDB `billing_docs` collection
3. Retrieved billing policy documents cached in session state for subsequent queries
4. Subsequent queries in same session: use cached documents (CAG approach)
5. LangChain chain handles both RAG (first query) and CAG (cached) paths
6. LLM uses OpenAI GPT-4 or GPT-3.5-turbo for response generation
7. Session cache includes: pricing tables, payment policies, invoice explanations
8. Unit tests verify hybrid strategy: RAG on first call, no retrieval on second call in same session
9. Integration test confirms accurate billing responses with appropriate caching behavior


## Story 3.5: Agent Integration and State Management

**As a** developer, **I want** agents integrated into the LangGraph workflow with proper state management, **so that** conversations maintain context and routing decisions are logged.

**Acceptance Criteria:**

1. Orchestrator graph includes conditional edges to route to appropriate agent based on classification
2. Agent responses flow back through orchestrator to maintain conversation state
3. Conversation history (user messages + agent responses) stored in LangGraph state
4. Session state persists: agent caches (CAG, Hybrid) maintained across turns
5. Routing decisions logged with metadata: timestamp, query, selected agent, confidence, rationale
6. Integration test simulates multi-turn conversation across different agents
7. State transitions verified: user query → routing → agent execution → response → history update



