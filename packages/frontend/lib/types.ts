export type AgentType = "billing" | "technical" | "policy"

export interface Message {
  role: "user" | "assistant"
  content: string
  timestamp: string
  metadata?: MessageMetadata
}

export interface MessageMetadata {
  agent?: AgentType
  routing_rationale?: string
  confidence?: number
  response_time_ms?: number
}

export interface Session {
  session_id: string
  created_at: string
  updated_at: string
  conversation_history: Message[]
  agent_cache_state?: {
    billing_cached_docs?: string[]
    policy_cached_docs?: string[]
  }
}

export interface ChatRequest {
  message: string
  session_id?: string
}

export interface StreamEvent {
  type: "routing" | "token" | "complete" | "error"
  content: string
  metadata?: {
    agent?: AgentType
    rationale?: string
    confidence?: number
    session_id?: string
    response_time_ms?: number
    error_code?: string
  }
}

export interface ApiError {
  error: {
    code: string
    message: string
    details?: Record<string, unknown>
    timestamp: string
    requestId?: string
  }
}

