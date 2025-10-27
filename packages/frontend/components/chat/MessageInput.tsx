"use client"

import { useState, useRef, KeyboardEvent } from "react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import { Send } from "lucide-react"

interface MessageInputProps {
  onSubmit: (message: string) => void
  disabled: boolean
}

const MAX_MESSAGE_LENGTH = 2000

export function MessageInput({ onSubmit, disabled }: MessageInputProps) {
  const [message, setMessage] = useState("")
  const inputRef = useRef<HTMLInputElement>(null)

  const handleSubmit = () => {
    const trimmed = message.trim()
    if (trimmed && !disabled) {
      onSubmit(trimmed)
      setMessage("")
      setTimeout(() => inputRef.current?.focus(), 0)
    }
  }

  const handleKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault()
      handleSubmit()
    }
  }

  const charCount = message.length
  const isOverLimit = charCount > MAX_MESSAGE_LENGTH

  return (
    <div className="border-t bg-background p-4">
      <div className="max-w-4xl mx-auto flex gap-2">
        <div className="flex-1">
          <Input
            ref={inputRef}
            type="text"
            placeholder={
              disabled
                ? "AI is responding..."
                : "Ask a question about billing, technical support, or policies..."
            }
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={handleKeyDown}
            disabled={disabled}
            maxLength={MAX_MESSAGE_LENGTH}
            className="w-full"
          />
          {charCount > 0 && (
            <p
              className={`text-xs mt-1 ${
                isOverLimit ? "text-destructive" : "text-muted-foreground"
              }`}
            >
              {charCount} / {MAX_MESSAGE_LENGTH}
            </p>
          )}
        </div>
        <Button
          onClick={handleSubmit}
          disabled={disabled || !message.trim() || isOverLimit}
          size="icon"
          aria-label="Send message"
        >
          <Send className="h-4 w-4" />
        </Button>
      </div>
    </div>
  )
}

