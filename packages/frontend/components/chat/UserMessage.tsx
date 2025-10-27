import { Card } from "@/components/ui/card"
import { formatTimestamp } from "@/lib/utils"
import type { Message } from "@/lib/types"

interface UserMessageProps {
  message: Message
}

export function UserMessage({ message }: UserMessageProps) {
  return (
    <div className="flex justify-end">
      <div className="max-w-[80%]">
        <Card className="bg-blue-100 border-blue-200 p-4">
          <p className="text-sm whitespace-pre-wrap break-words">
            {message.content}
          </p>
        </Card>
        <p className="text-xs text-muted-foreground mt-1 text-right">
          {formatTimestamp(message.timestamp)}
        </p>
      </div>
    </div>
  )
}

