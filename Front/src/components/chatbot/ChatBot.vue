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
  el.style.height = Math.min(el.scrollHeight, 160) + 'px'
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
  <!-- 전체 컨테이너 -->
  <div class="chatbot-wrapper">
    
    <!-- 메시지 스크롤 영역 -->
    <div ref="scrollContainer" class="messages-scroll-area">
      
      <!-- 초기 화면 -->
      <div v-if="messages.length === 0" class="initial-screen">
        <div class="initial-content">
          <h1 class="text-4xl font-bold text-gray-800 mb-2">무엇을 도와드릴까요?</h1>
          <p class="text-xl text-gray-400">SSAFY AI 챗봇</p>
        </div>
      </div>

      <!-- 메시지 목록 -->
      <div v-else class="messages-list">
        <div v-for="(m, i) in messages" :key="i" class="message-item" :class="m.role">
          <div class="message-bubble" :class="m.role">
            {{ m.content }}
          </div>
        </div>
      </div>
    </div>

    <!-- 입력창 고정 -->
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
            <Send :size="22" />
          </button>
        </div>
        <p class="disclaimer">SSAFY AI는 실수를 할 수 있습니다. 중요한 정보를 확인하세요.</p>
      </div>
    </div>
  </div>
</template>

<style scoped>
/* 전체 컨테이너 */
.chatbot-wrapper {
  position: relative;
  width: 100%;
  height: 100%;
  background-color: white;
  overflow: hidden;
}

/* 메시지 스크롤 영역 */
.messages-scroll-area {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  overflow-y: auto;
  overflow-x: hidden;
  padding-bottom: 150px;
  scroll-behavior: smooth;
}

.messages-scroll-area::-webkit-scrollbar {
  width: 5px;
}

.messages-scroll-area::-webkit-scrollbar-thumb {
  background: #E5E7EB;
  border-radius: 10px;
}

/* 초기 화면 */
.initial-screen {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: calc(100vh - 300px);
  padding: 2rem 1rem;
}

.initial-content {
  text-align: center;
  max-width: 850px;
}

/* 메시지 목록 */
.messages-list {
  max-width: 850px;
  margin: 0 auto;
  padding: 2rem 1rem 2rem 1rem;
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
  padding: 12px 24px;
  border-radius: 24px;
  font-size: 15px;
  line-height: 1.6;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
  word-wrap: break-word;
  white-space: pre-wrap;
}

.message-bubble.user {
  background-color: #3B82F6;
  color: white;
  border: 1px solid #2563EB;
}

.message-bubble.assistant {
  background-color: #F3F4F6;
  color: #1F2937;
  border: 1px solid #E5E7EB;
}

/* 입력창 고정 영역 */
.input-fixed-bottom {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: white;
  border-top: 1px solid #F3F4F6;
  box-shadow: 0 -4px 10px rgba(0, 0, 0, 0.03);
  z-index: 10;
}

.input-container {
  max-width: 850px;
  margin: 0 auto;
  padding: 1rem 1rem 1.5rem 1rem;
}

.input-box {
  background-color: #F0F4F9;
  border-radius: 28px;
  display: flex;
  align-items: flex-end;
  padding: 0.5rem 1rem;
  border: 1px solid transparent;
  box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
  transition: border-color 0.2s;
}

.input-box:focus-within {
  border-color: #E5E7EB;
}

.input-textarea {
  flex: 1;
  background: transparent;
  border: none;
  outline: none;
  padding: 0.75rem 0.5rem;
  font-size: 15px;
  line-height: 1.5;
  resize: none !important;
  max-height: 160px;
  font-family: inherit;
}

.send-button {
  flex-shrink: 0;
  padding: 0.5rem;
  margin-bottom: 0.375rem;
  color: #3B82F6;
  background: none;
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: opacity 0.2s;
}

.send-button:disabled {
  opacity: 0.3;
  cursor: not-allowed;
}

.send-button:not(:disabled):hover {
  opacity: 0.8;
}

.disclaimer {
  font-size: 10px;
  text-align: center;
  color: #9CA3AF;
  margin-top: 0.75rem;
}
</style>