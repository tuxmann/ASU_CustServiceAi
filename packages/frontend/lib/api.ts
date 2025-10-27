import type { ChatRequest, Session, StreamEvent, ApiError } from "./types"

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"

export class ApiException extends Error {
  constructor(
    public code: string,
    message: string,
    public details?: Record<string, unknown>
  ) {
    super(message)
    this.name = "ApiException"
  }
}

export async function sendChatMessage(
  message: string,
  sessionId?: string
): Promise<ReadableStream<Uint8Array>> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        message,
        session_id: sessionId,
      } as ChatRequest),
    })

    if (!response.ok) {
      const error: ApiError = await response.json()
      throw new ApiException(
        error.error.code,
        error.error.message,
        error.error.details
      )
    }

    if (!response.body) {
      throw new ApiException("STREAM_ERROR", "Response body is null")
    }

    return response.body
  } catch (error) {
    if (error instanceof ApiException) {
      throw error
    }
    if (error instanceof TypeError) {
      throw new ApiException("NETWORK_ERROR", "Unable to connect to server")
    }
    throw new ApiException(
      "UNKNOWN_ERROR",
      error instanceof Error ? error.message : "An unexpected error occurred"
    )
  }
}

export async function getSession(sessionId: string): Promise<Session> {
  try {
    const response = await fetch(
      `${API_BASE_URL}/api/v1/sessions/${sessionId}`,
      {
        method: "GET",
        headers: {
          "Content-Type": "application/json",
        },
      }
    )

    if (!response.ok) {
      if (response.status === 404) {
        throw new ApiException("SESSION_NOT_FOUND", "Session not found")
      }
      const error: ApiError = await response.json()
      throw new ApiException(error.error.code, error.error.message)
    }

    return await response.json()
  } catch (error) {
    if (error instanceof ApiException) {
      throw error
    }
    throw new ApiException(
      "NETWORK_ERROR",
      "Unable to fetch session"
    )
  }
}

export async function listSessions(): Promise<
  Array<{
    session_id: string
    created_at: string
    updated_at: string
    message_count: number
  }>
> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/v1/sessions`, {
      method: "GET",
      headers: {
        "Content-Type": "application/json",
      },
    })

    if (!response.ok) {
      const error: ApiError = await response.json()
      throw new ApiException(error.error.code, error.error.message)
    }

    return await response.json()
  } catch (error) {
    if (error instanceof ApiException) {
      throw error
    }
    throw new ApiException(
      "NETWORK_ERROR",
      "Unable to fetch sessions"
    )
  }
}

export function parseSSEEvent(data: string): StreamEvent | null {
  try {
    // SSE format: data: {"type": "token", "content": "..."}
    if (data.startsWith("data: ")) {
      const jsonStr = data.slice(6).trim()
      if (jsonStr === "[DONE]" || jsonStr === "") {
        return null
      }
      return JSON.parse(jsonStr) as StreamEvent
    }
    return null
  } catch (error) {
    console.error("Failed to parse SSE event:", error, data)
    return null
  }
}

