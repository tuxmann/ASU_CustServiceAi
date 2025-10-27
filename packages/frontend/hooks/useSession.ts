import { useState, useEffect } from "react"

const SESSION_KEY = "customer-service-ai-session-id"

export function useSession() {
  const [sessionId, setSessionId] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    // Load session ID from localStorage on mount
    const storedSessionId = localStorage.getItem(SESSION_KEY)
    setSessionId(storedSessionId)
    setIsLoading(false)
  }, [])

  const saveSession = (newSessionId: string) => {
    localStorage.setItem(SESSION_KEY, newSessionId)
    setSessionId(newSessionId)
  }

  const clearSession = () => {
    localStorage.removeItem(SESSION_KEY)
    setSessionId(null)
  }

  return {
    sessionId,
    isLoading,
    saveSession,
    clearSession,
  }
}

