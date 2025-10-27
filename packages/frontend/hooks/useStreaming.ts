import { useState, useCallback } from "react"
import { sendChatMessage, parseSSEEvent, ApiException } from "@/lib/api"
import type { Message, StreamEvent, AgentType } from "@/lib/types"

interface UseStreamingResult {
  isStreaming: boolean
  error: string | null
  startStreaming: (message: string, sessionId?: string) => Promise<void>
  cancelStreaming: () => void
}

export function useStreaming(
  onMessage: (message: Message) => void,
  onSessionId: (sessionId: string) => void
): UseStreamingResult {
  const [isStreaming, setIsStreaming] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [abortController, setAbortController] =
    useState<AbortController | null>(null)

  const cancelStreaming = useCallback(() => {
    if (abortController) {
      abortController.abort()
      setAbortController(null)
      setIsStreaming(false)
    }
  }, [abortController])

  const startStreaming = useCallback(
    async (message: string, sessionId?: string) => {
      setIsStreaming(true)
      setError(null)

      const controller = new AbortController()
      setAbortController(controller)

      let currentContent = ""
      let currentAgent: AgentType | undefined
      let currentSessionId: string | undefined

      try {
        const stream = await sendChatMessage(message, sessionId)
        const reader = stream.getReader()
        const decoder = new TextDecoder()

        while (true) {
          const { done, value } = await reader.read()

          if (done) break

          const chunk = decoder.decode(value, { stream: true })
          const lines = chunk.split("\n")

          for (const line of lines) {
            if (!line.trim() || line.startsWith(":")) continue

            const event = parseSSEEvent(line)
            if (!event) continue

            switch (event.type) {
              case "routing":
                currentAgent = event.metadata?.agent
                // Optionally show routing notification
                break

              case "token":
                currentContent += event.content
                // Update message in real-time
                onMessage({
                  role: "assistant",
                  content: currentContent,
                  timestamp: new Date().toISOString(),
                  metadata: {
                    agent: currentAgent,
                  },
                })
                break

              case "complete":
                currentSessionId = event.metadata?.session_id
                if (currentSessionId) {
                  onSessionId(currentSessionId)
                }
                // Final message update
                onMessage({
                  role: "assistant",
                  content: currentContent,
                  timestamp: new Date().toISOString(),
                  metadata: {
                    agent: currentAgent,
                    response_time_ms: event.metadata?.response_time_ms,
                  },
                })
                break

              case "error":
                throw new ApiException(
                  event.metadata?.error_code || "STREAM_ERROR",
                  event.content
                )
            }
          }
        }
      } catch (err) {
        if (err instanceof ApiException) {
          setError(err.message)
        } else if (err instanceof Error && err.name === "AbortError") {
          // User cancelled, not an error
          setError(null)
        } else {
          setError("An unexpected error occurred")
        }
      } finally {
        setIsStreaming(false)
        setAbortController(null)
      }
    },
    [onMessage, onSessionId]
  )

  return {
    isStreaming,
    error,
    startStreaming,
    cancelStreaming,
  }
}

