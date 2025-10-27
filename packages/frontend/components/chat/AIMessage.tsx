import { Card } from "@/components/ui/card"
import { AgentBadge } from "@/components/AgentBadge"
import { formatTimestamp } from "@/lib/utils"
import type { Message } from "@/lib/types"
import ReactMarkdown from "react-markdown"

interface AIMessageProps {
  message: Message
  isStreaming?: boolean
}

export function AIMessage({ message, isStreaming = false }: AIMessageProps) {
  return (
    <div className="flex justify-start">
      <div className="max-w-[80%]">
        <Card className="bg-gray-100 border-gray-200 p-4">
          {message.metadata?.agent && (
            <div className="mb-2">
              <AgentBadge agent={message.metadata.agent} />
            </div>
          )}
          <div
            className={`prose prose-sm max-w-none ${
              isStreaming ? "streaming-cursor" : ""
            }`}
          >
            <ReactMarkdown>{message.content}</ReactMarkdown>
          </div>
        </Card>
        <p className="text-xs text-muted-foreground mt-1">
          {formatTimestamp(message.timestamp)}
        </p>
      </div>
    </div>
  )
}

