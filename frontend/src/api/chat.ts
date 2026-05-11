// src/api/chat.ts

import type { ChatRequest, StreamResponse } from '@/types/chat'

// Use Vite proxy in development, direct URL in production
const API_BASE = import.meta.env.DEV ? '' : 'http://localhost:8000'

export async function* streamMessageApi(
  request: ChatRequest
): AsyncGenerator<StreamResponse> {
  const response = await fetch(`${API_BASE}/api/v1/chat/stream`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${getAuthToken()}`
    },
    body: JSON.stringify(request)
  })

  if (!response.ok) {
    throw new Error(`HTTP error! status: ${response.status}`)
  }

  const reader = response.body?.getReader()
  if (!reader) {
    throw new Error('No reader available')
  }

  const decoder = new TextDecoder()
  let buffer = ''

  try {
    while (true) {
      const { done, value } = await reader.read()
      
      if (done) {
        break
      }

      buffer += decoder.decode(value, { stream: true })
      const lines = buffer.split('\n')
      buffer = lines.pop() || ''

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = line.slice(6)
          
          if (data === '[DONE]') {
            return
          }

          try {
            const parsed: StreamResponse = JSON.parse(data)
            yield parsed
          } catch (e) {
            console.warn('Failed to parse SSE data:', data)
          }
        }
      }
    }
  } finally {
    reader.releaseLock()
  }
}

function getAuthToken(): string {
  // TODO: Implement JWT token retrieval
  return localStorage.getItem('auth_token') || ''
}

export async function getConversationHistory(conversationId: string) {
  const response = await fetch(`${API_BASE}/api/v1/chat/history/${conversationId}`, {
    headers: {
      'Authorization': `Bearer ${getAuthToken()}`
    }
  })

  if (!response.ok) {
    throw new Error(`HTTP error! status: ${response.status}`)
  }

  return response.json()
}
