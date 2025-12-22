<script setup lang="ts">
import { ref, watch, nextTick } from 'vue'
import { Send } from 'lucide-vue-next'
import api from '../../api'
import { useChat } from '../../stores/chat'

const { currentSessionId, fetchSessions, setSessionId } = useChat()

type Message = { role: 'user' | 'assistant'; content: string }
const messages = ref<Message[]>([])
const inputMessage = ref('')
const isLoading = ref(false)
const scrollContainer = ref<HTMLElement | null>(null)

const scrollToBottom = async () => {
  await nextTick()
  if (scrollContainer.value) {
    scrollContainer.value.scrollTop = scrollContainer.value.scrollHeight
  }
}

const autoResize = (el: HTMLTextAreaElement) => {
  el.style.height = 'auto'
  el.style.height = Math.min(el.scrollHeight, 120) + 'px'
}

const loadMessages = async (sessionId: string) => {
  if (!sessionId) {
    messages.value = []
    return
  }
  try {
    const res = await api.get(`/chat/session/${sessionId}/`)
    messages.value = res.data.flatMap((i: any) => [
      { role: 'user', content: i.query },
      { role: 'assistant', content: i.response },
    ])
    scrollToBottom()
  } catch (err) {
    console.error("메시지 로드 실패:", err)
  }
}

watch(currentSessionId, loadMessages, { immediate: true })

const handleSend = async () => {
  const text = inputMessage.value.trim()
  if (!text || isLoading.value) return

  messages.value.push({ role: 'user', content: text })
  inputMessage.value = ''
  isLoading.value = true
  scrollToBottom()

  try {
    const res = await api.post('/chatbot/', {
      query: text,
      session_id: currentSessionId.value || undefined,
    })
    if (!currentSessionId.value) setSessionId(res.data.session_id)
    messages.value.push({ role: 'assistant', content: res.data.response })
    
    await fetchSessions() 
  } finally {
    isLoading.value = false
    scrollToBottom()
  }
}

const onKeydown = (e: KeyboardEvent) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    handleSend()
  }
}
</script>

<template>
  <div class="chatbot-wrapper">
    <div ref="scrollContainer" class="messages-scroll-area">
      <div v-if="messages.length === 0" class="initial-screen">
        <div class="initial-content">
          <h1 class="text-4xl font-bold text-gray-800 mb-2">무엇을 도와드릴까요?</h1>
          <p class="text-xl text-gray-400">SSAFY AI 챗봇</p>
        </div>
      </div>

      <div v-else class="messages-list">
        <div v-for="(m, i) in messages" :key="i" class="message-item" :class="m.role">
          <div class="message-bubble" :class="m.role">
            {{ m.content }}
          </div>
        </div>
      </div>
    </div>

    <div class="input-fixed-bottom">
      <div class="input-container">
        <div class="input-box">
          <textarea
            v-model="inputMessage"
            rows="1"
            class="input-textarea"
            placeholder="메시지를 입력하세요"
            @keydown="onKeydown"
            @input="e => autoResize(e.target as HTMLTextAreaElement)"
          />
          <button 
            @click="handleSend" 
            :disabled="!inputMessage.trim() || isLoading" 
            class="send-button"
          >
            <Send :size="20" />
          </button>
        </div>
        <p class="disclaimer">SSAFY ALPHA는 실수를 할 수 있습니다. 중요한 정보를 확인하세요.</p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.chatbot-wrapper {
  display: flex;
  flex-direction: column;
  position: fixed;
  top: 80px;
  left: 288px;
  right: 0;
  bottom: 0;
  background-color: white;
  overflow: hidden;
  z-index: 1;
}

.messages-scroll-area {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 0;
  padding-bottom: 120px;
  scroll-behavior: smooth;
}

.messages-scroll-area::-webkit-scrollbar {
  width: 5px;
}

.messages-scroll-area::-webkit-scrollbar-thumb {
  background: #E5E7EB;
  border-radius: 10px;
}

.initial-screen {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: calc(100vh - 280px);
  padding: 0 1rem;
}

.initial-content {
  text-align: center;
  max-width: 850px;
}

.messages-list {
  max-width: 800px;
  margin: 0 auto;
  padding: 0 1rem;
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.message-item {
  display: flex;
  width: 100%;
}

.message-item.user {
  justify-content: flex-end;
}

.message-item.assistant {
  justify-content: flex-start;
}

.message-bubble {
  max-width: 85%;
  padding: 12px 20px;
  border-radius: 20px;
  font-size: 15px;
  line-height: 1.6;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08);
}

.message-bubble.user {
  background-color: #3B82F6;
  color: white;
}

.message-bubble.assistant {
  background-color: #F3F4F6;
  color: #1F2937;
}

.input-fixed-bottom {
  position: fixed;
  bottom: 0;
  left: 288px;
  right: 0;
  background: white;
  z-index: 10;
}

.input-container {
  max-width: 800px;
  margin: 0 auto;
  padding: 1rem;
}

.input-box {
  background-color: #F3F4F6;
  border-radius: 24px;
  display: flex;
  align-items: flex-end;
  padding: 0.5rem 0.75rem;
  border: 1px solid #E5E7EB;
  transition: all 0.2s;
}

.input-box:focus-within {
  border-color: #3B82F6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.input-textarea {
  flex: 1;
  background: transparent;
  border: none;
  outline: none;
  padding: 0.5rem;
  font-size: 15px;
  line-height: 1.5;
  resize: none;
  max-height: 120px;
}

.send-button {
  flex-shrink: 0;
  padding: 0.5rem;
  color: #3B82F6;
  background: none;
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: opacity 0.2s;
  border-radius: 50%;
}

.send-button:hover:not(:disabled) {
  background-color: rgba(59, 130, 246, 0.1);
}

.send-button:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}

.disclaimer {
  font-size: 11px;
  text-align: center;
  color: #9CA3AF;
  margin-top: 0.5rem;
}
</style>