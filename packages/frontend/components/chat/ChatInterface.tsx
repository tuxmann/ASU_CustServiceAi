"use client"

import { useState, useEffect, useCallback } from "react"
import { MessageList } from "./MessageList"
import { MessageInput } from "./MessageInput"
import { Button } from "@/components/ui/button"
import { PlusCircle } from "lucide-react"
import { useSession } from "@/hooks/useSession"
import { useStreaming } from "@/hooks/useStreaming"
import { getSession } from "@/lib/api"
import type { Message } from "@/lib/types"

export function ChatInterface() {
  const [messages, setMessages] = useState<Message[]>([])
  const { sessionId, isLoading: isSessionLoading, saveSession, clearSession } = useSession()

  // Handle new messages from streaming
  const handleNewMessage = useCallback((message: Message) => {
    setMessages((prev) => {
      // Check if this is an update to the last message (streaming)
      if (prev.length > 0 && prev[prev.length - 1].role === message.role) {
        return [...prev.slice(0, -1), message]
      }
      return [...prev, message]
    })
  }, [])

  // Handle session ID from streaming response
  const handleSessionId = useCallback(
    (newSessionId: string) => {
      if (!sessionId) {
        saveSession(newSessionId)
      }
    },
    [sessionId, saveSession]
  )

  const { isStreaming, error, startStreaming } = useStreaming(
    handleNewMessage,
    handleSessionId
  )

  // Load existing session on mount
  useEffect(() => {
    if (!isSessionLoading && sessionId) {
      getSession(sessionId)
        .then((session) => {
          setMessages(session.conversation_history)
        })
        .catch((error) => {
          console.error("Failed to load session:", error)
          // Clear invalid session
          clearSession()
        })
    }
  }, [sessionId, isSessionLoading, clearSession])

  const handleSubmit = async (message: string) => {
    // Add user message immediately
    const userMessage: Message = {
      role: "user",
      content: message,
      timestamp: new Date().toISOString(),
    }
    setMessages((prev) => [...prev, userMessage])

    // Start streaming AI response
    await startStreaming(message, sessionId || undefined)
  }

  const handleNewChat = () => {
    if (window.confirm("Start a new chat? Current conversation will be saved.")) {
      clearSession()
      setMessages([])
    }
  }

  return (
    <div className="flex flex-col h-screen">
      {/* Header */}
      <div className="border-b bg-background px-6 py-3 flex justify-between items-center">
        <div>
          <h1 className="text-xl font-bold">Customer Service AI</h1>
          {sessionId && (
            <p className="text-xs text-muted-foreground">
              Session: {sessionId.slice(0, 8)}...
            </p>
          )}
        </div>
        <Button
          variant="outline"
          size="sm"
          onClick={handleNewChat}
          disabled={isStreaming || messages.length === 0}
        >
          <PlusCircle className="mr-2 h-4 w-4" />
          New Chat
        </Button>
      </div>

      {/* Messages */}
      <MessageList messages={messages} isStreaming={isStreaming} />

      {/* Error Display */}
      {error && (
        <div className="mx-4 mb-4 p-3 bg-destructive/10 text-destructive rounded-md text-sm">
          {error}
        </div>
      )}

      {/* Input */}
      <MessageInput onSubmit={handleSubmit} disabled={isStreaming} />
    </div>
  )
}

