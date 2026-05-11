export interface Message {
  id: string
  role: 'user' | 'assistant' | 'system'
  content: string
  timestamp: number
  agent?: string
  isStreaming?: boolean
}

export interface Conversation {
  id: string
  messages: Message[]
  createdAt: number
  updatedAt: number
}

export interface StreamResponse {
  content: string
  done: boolean
  agent?: string
}

export interface ChatRequest {
  message: string
  conversation_id?: string
}

export type MessageRole = 'user' | 'assistant' | 'system'
