"use client"

import { useEffect, useRef } from "react"
import { ScrollArea } from "@/components/ui/scroll-area"
import { UserMessage } from "./UserMessage"
import { AIMessage } from "./AIMessage"
import type { Message } from "@/lib/types"

interface MessageListProps {
  messages: Message[]
  isStreaming: boolean
}

export function MessageList({ messages, isStreaming }: MessageListProps) {
  const scrollRef = useRef<HTMLDivElement>(null)

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    if (scrollRef.current) {
      const scrollElement = scrollRef.current
      scrollElement.scrollTop = scrollElement.scrollHeight
    }
  }, [messages, isStreaming])

  if (messages.length === 0) {
    return (
      <div className="flex-1 flex items-center justify-center p-8">
        <div className="text-center max-w-md">
          <h2 className="text-2xl font-bold mb-2">
            How can I help you today?
          </h2>
          <p className="text-muted-foreground mb-6">
            Ask me about billing, technical support, or policies
          </p>
          <div className="grid gap-2">
            <div className="text-sm text-muted-foreground text-left p-3 border rounded-md hover:bg-accent cursor-pointer transition-colors">
              "How do I update my payment method?"
            </div>
            <div className="text-sm text-muted-foreground text-left p-3 border rounded-md hover:bg-accent cursor-pointer transition-colors">
              "Why is my connection slow?"
            </div>
            <div className="text-sm text-muted-foreground text-left p-3 border rounded-md hover:bg-accent cursor-pointer transition-colors">
              "What is your refund policy?"
            </div>
          </div>
        </div>
      </div>
    )
  }

  return (
    <ScrollArea className="flex-1 p-4">
      <div ref={scrollRef} className="max-w-4xl mx-auto space-y-4">
        {messages.map((message, index) => {
          const isLastMessage = index === messages.length - 1
          const showStreaming = isLastMessage && isStreaming && message.role === "assistant"

          return message.role === "user" ? (
            <UserMessage key={index} message={message} />
          ) : (
            <AIMessage
              key={index}
              message={message}
              isStreaming={showStreaming}
            />
          )
        })}
      </div>
    </ScrollArea>
  )
}

