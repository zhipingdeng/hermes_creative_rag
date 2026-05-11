<script setup lang="ts">
import { ref, nextTick, watch } from 'vue'
import { useChatStore } from '@/stores/chat'
import { storeToRefs } from 'pinia'

const chatStore = useChatStore()
const { messages, isLoading, error } = storeToRefs(chatStore)

const inputMessage = ref('')
const messagesContainer = ref<HTMLElement | null>(null)

// Auto-scroll to bottom when new messages arrive
watch(messages, async () => {
  await nextTick()
  scrollToBottom()
}, { deep: true })

function scrollToBottom() {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

async function handleSend() {
  if (!inputMessage.value.trim() || isLoading.value) return

  const message = inputMessage.value
  inputMessage.value = ''

  await chatStore.sendMessage(message)
}

function handleKeydown(event: KeyboardEvent) {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault()
    handleSend()
  }
}

function formatTime(timestamp: number): string {
  return new Date(timestamp).toLocaleTimeString('zh-CN', {
    hour: '2-digit',
    minute: '2-digit'
  })
}
</script>

<template>
  <div class="chat-widget">
    <!-- Header -->
    <div class="chat-header">
      <div class="header-title">
        <span class="logo">🤖</span>
        <h2>Creative RAG</h2>
      </div>
      <div class="header-actions">
        <button 
          class="btn-icon" 
          title="清空对话"
          @click="chatStore.clearConversation()"
        >
          🗑️
        </button>
      </div>
    </div>

    <!-- Messages -->
    <div ref="messagesContainer" class="messages-container">
      <div v-if="messages.length === 0" class="empty-state">
        <div class="empty-icon">💬</div>
        <p>开始对话吧！</p>
        <p class="empty-hint">支持文本、PDF、图片等多模态内容</p>
      </div>

      <div 
        v-for="msg in messages" 
        :key="msg.id" 
        :class="['message', `message-${msg.role}`]"
      >
        <div class="message-avatar">
          {{ msg.role === 'user' ? '👤' : '🤖' }}
        </div>
        <div class="message-content">
          <div class="message-header">
            <span class="message-role">
              {{ msg.role === 'user' ? '你' : msg.agent || 'AI' }}
            </span>
            <span class="message-time">{{ formatTime(msg.timestamp) }}</span>
          </div>
          <div class="message-text">
            {{ msg.content }}
            <span v-if="msg.isStreaming" class="typing-cursor">|</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Error message -->
    <div v-if="error" class="error-message">
      ⚠️ {{ error }}
    </div>

    <!-- Input area -->
    <div class="input-area">
      <div class="input-wrapper">
        <textarea
          v-model="inputMessage"
          placeholder="输入消息... (Enter 发送, Shift+Enter 换行)"
          :disabled="isLoading"
          @keydown="handleKeydown"
          rows="1"
        />
        <button 
          class="btn-send"
          :disabled="!inputMessage.trim() || isLoading"
          @click="handleSend"
        >
          <span v-if="isLoading" class="loading-spinner">⏳</span>
          <span v-else>发送</span>
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.chat-widget {
  display: flex;
  flex-direction: column;
  height: 100vh;
  max-width: 900px;
  margin: 0 auto;
  background: var(--bg-primary, #0e0e14);
  color: var(--text-primary, #e8e6e3);
  font-family: 'Outfit', 'JetBrains Mono', sans-serif;
}

.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  background: var(--bg-secondary, #14141e);
  border-bottom: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.06));
}

.header-title {
  display: flex;
  align-items: center;
  gap: 12px;
}

.logo {
  font-size: 24px;
}

.header-title h2 {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  background: linear-gradient(135deg, #f59e0b, #f97316);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.btn-icon {
  background: none;
  border: none;
  font-size: 20px;
  cursor: pointer;
  padding: 8px;
  border-radius: 8px;
  transition: background 0.2s;
}

.btn-icon:hover {
  background: var(--bg-tertiary, #1a1a28);
}

.messages-container {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: var(--text-muted, #55556a);
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.empty-state p {
  margin: 4px 0;
  font-size: 16px;
}

.empty-hint {
  font-size: 14px;
  opacity: 0.7;
}

.message {
  display: flex;
  gap: 12px;
  max-width: 80%;
}

.message-user {
  align-self: flex-end;
  flex-direction: row-reverse;
}

.message-assistant {
  align-self: flex-start;
}

.message-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  background: var(--bg-tertiary, #1a1a28);
  flex-shrink: 0;
}

.message-content {
  background: var(--bg-secondary, #14141e);
  border-radius: 16px;
  padding: 12px 16px;
  border: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.06));
}

.message-user .message-content {
  background: linear-gradient(135deg, #f59e0b, #f97316);
  color: #000;
}

.message-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
  font-size: 12px;
}

.message-role {
  font-weight: 600;
  color: var(--text-secondary, #8a8a9a);
}

.message-user .message-role {
  color: rgba(0, 0, 0, 0.7);
}

.message-time {
  color: var(--text-muted, #55556a);
}

.message-user .message-time {
  color: rgba(0, 0, 0, 0.5);
}

.message-text {
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}

.typing-cursor {
  animation: blink 1s infinite;
  color: var(--amber-500, #f59e0b);
}

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
}

.error-message {
  padding: 12px 24px;
  background: rgba(239, 68, 68, 0.1);
  color: #ef4444;
  font-size: 14px;
  border-top: 1px solid rgba(239, 68, 68, 0.2);
}

.input-area {
  padding: 16px 24px;
  background: var(--bg-secondary, #14141e);
  border-top: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.06));
}

.input-wrapper {
  display: flex;
  gap: 12px;
  align-items: flex-end;
}

textarea {
  flex: 1;
  background: var(--bg-tertiary, #1a1a28);
  border: 1px solid var(--border-subtle, rgba(255, 255, 255, 0.06));
  border-radius: 12px;
  padding: 12px 16px;
  color: var(--text-primary, #e8e6e3);
  font-family: inherit;
  font-size: 14px;
  resize: none;
  min-height: 48px;
  max-height: 120px;
  transition: border-color 0.2s;
}

textarea:focus {
  outline: none;
  border-color: var(--amber-500, #f59e0b);
}

textarea:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-send {
  background: linear-gradient(135deg, #f59e0b, #f97316);
  color: #000;
  border: none;
  border-radius: 12px;
  padding: 12px 24px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  white-space: nowrap;
}

.btn-send:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(245, 158, 11, 0.3);
}

.btn-send:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.loading-spinner {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

/* Scrollbar styling */
.messages-container::-webkit-scrollbar {
  width: 6px;
}

.messages-container::-webkit-scrollbar-track {
  background: transparent;
}

.messages-container::-webkit-scrollbar-thumb {
  background: var(--bg-tertiary, #1a1a28);
  border-radius: 3px;
}

.messages-container::-webkit-scrollbar-thumb:hover {
  background: var(--text-muted, #55556a);
}

/* Responsive */
@media (max-width: 768px) {
  .chat-widget {
    max-width: 100%;
  }

  .message {
    max-width: 90%;
  }

  .chat-header {
    padding: 12px 16px;
  }

  .messages-container {
    padding: 16px;
  }

  .input-area {
    padding: 12px 16px;
  }
}
</style>
