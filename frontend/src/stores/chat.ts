// src/stores/chat.ts

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { v4 as uuidv4 } from 'uuid'
import type { Message, Conversation } from '@/types/chat'
import { streamMessageApi } from '@/api/chat'

export const useChatStore = defineStore('chat', () => {
  // State
  const conversations = ref<Map<string, Conversation>>(new Map())
  const currentConversationId = ref<string | null>(null)
  const isLoading = ref(false)
  const error = ref<string | null>(null)

  // Getters
  const currentConversation = computed(() => {
    if (!currentConversationId.value) return null
    return conversations.value.get(currentConversationId.value) || null
  })

  const messages = computed(() => {
    return currentConversation.value?.messages || []
  })

  // Actions
  function createConversation(): string {
    const id = uuidv4()
    const conversation: Conversation = {
      id,
      messages: [],
      createdAt: Date.now(),
      updatedAt: Date.now()
    }
    conversations.value.set(id, conversation)
    currentConversationId.value = id
    return id
  }

  function setCurrentConversation(id: string) {
    if (conversations.value.has(id)) {
      currentConversationId.value = id
    }
  }

  function addMessage(message: Omit<Message, 'id' | 'timestamp'>): Message {
    if (!currentConversationId.value) {
      createConversation()
    }

    const conversation = conversations.value.get(currentConversationId.value!)
    if (!conversation) {
      throw new Error('No active conversation')
    }

    const newMessage: Message = {
      ...message,
      id: uuidv4(),
      timestamp: Date.now()
    }

    conversation.messages.push(newMessage)
    conversation.updatedAt = Date.now()

    return newMessage
  }

  function updateMessage(messageId: string, updates: Partial<Message>) {
    const conversation = currentConversation.value
    if (!conversation) return

    const messageIndex = conversation.messages.findIndex((m: Message) => m.id === messageId)
    if (messageIndex === -1) return

    conversation.messages[messageIndex] = {
      ...conversation.messages[messageIndex],
      ...updates
    }
  }

  async function sendMessage(content: string) {
    if (!content.trim() || isLoading.value) return

    // Add user message
    addMessage({
      role: 'user',
      content: content.trim()
    })

    // Create placeholder AI message
    const aiMessage = addMessage({
      role: 'assistant',
      content: '',
      isStreaming: true
    })

    isLoading.value = true
    error.value = null

    try {
      const stream = streamMessageApi({
        message: content.trim(),
        conversation_id: currentConversationId.value || undefined
      })

      let fullContent = ''

      for await (const chunk of stream) {
        fullContent += chunk.content
        updateMessage(aiMessage.id, {
          content: fullContent,
          agent: chunk.agent
        })
      }

      updateMessage(aiMessage.id, {
        isStreaming: false
      })
    } catch (err) {
      error.value = err instanceof Error ? err.message : 'Unknown error'
      updateMessage(aiMessage.id, {
        content: `Error: ${error.value}`,
        isStreaming: false
      })
    } finally {
      isLoading.value = false
    }
  }

  function clearConversation() {
    if (currentConversationId.value) {
      conversations.value.delete(currentConversationId.value)
      currentConversationId.value = null
    }
  }

  function clearAllConversations() {
    conversations.value.clear()
    currentConversationId.value = null
  }

  return {
    // State
    conversations,
    currentConversationId,
    isLoading,
    error,

    // Getters
    currentConversation,
    messages,

    // Actions
    createConversation,
    setCurrentConversation,
    addMessage,
    updateMessage,
    sendMessage,
    clearConversation,
    clearAllConversations
  }
})
