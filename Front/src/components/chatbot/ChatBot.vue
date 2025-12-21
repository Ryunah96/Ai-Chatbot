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

  // 1. 사용자 메시지 즉시 추가
  messages.value.push({ role: 'user', content: text })
  inputMessage.value = ''
  isLoading.value = true
  scrollToBottom()

  try {
    // 2. API 호출
    const res = await api.post('/chatbot/', {
      query: text,
      session_id: currentSessionId.value || undefined,
    })
    
    // 세션 ID가 새로 생성된 경우 업데이트
    if (!currentSessionId.value && res.data.session_id) {
      setSessionId(res.data.session_id)
    }

    // 3. 답변 추가
    messages.value.push({ role: 'assistant', content: res.data.response })
    
    // 사이드바 목록 갱신을 위해 호출
    await fetchSessions() 
  } catch (err) {
    console.error("챗봇 응답 에러:", err)
    messages.value.push({ role: 'assistant', content: "죄송합니다. 응답을 생성하는 중 오류가 발생했습니다." })
  } finally {
    isLoading.value = false
    scrollToBottom()
  }
}

const onKeydown = (e: KeyboardEvent) => {
  // Cmd+Enter (Mac) or Ctrl+Enter (Windows/Linux) to send
  if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) {
    e.preventDefault()
    handleSend()
  }
}
</script>

<template>
  <div class="chatbot-wrapper">
    <!-- 메시지 스크롤 영역 -->
    <div ref="scrollContainer" class="messages-scroll-area">
      
      <!-- 초기 화면 -->
      <div v-if="messages.length === 0" class="initial-screen">
        <div class="initial-content">
          <h1 class="text-4xl font-bold text-gray-800 mb-2">무엇을 도와드릴까요?</h1>
          <p class="text-xl text-gray-400">SSAFY ALPHA AI 챗봇</p>
        </div>
      </div>

      <!-- 메시지 목록 -->
      <div v-else class="messages-list">
        <div v-for="(m, i) in messages" :key="i" class="message-item" :class="m.role">
          <div class="message-bubble" :class="m.role">
            {{ m.content }}
          </div>
        </div>
        
        <!-- 타이핑 인디케이터 (로딩 중일 때 표시) -->
        <div v-if="isLoading" class="message-item assistant">
          <div class="typing-indicator-wrapper">
            <div class="typing-indicator-bubble">
              <div class="typing-indicator">
                <span></span>
                <span></span>
                <span></span>
              </div>
            </div>
            <span class="typing-status-text">AI가 응답을 생성하고 있습니다...</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 입력창 고정 영역 -->
    <div class="input-fixed-bottom">
      <div class="input-container">
        <div class="input-box">
          <textarea
            v-model="inputMessage"
            rows="1"
            class="input-textarea"
            placeholder="메시지를 입력하세요 (전송: Cmd+Enter)"
            @keydown="onKeydown"
            @input="e => autoResize(e.target as HTMLTextAreaElement)"
          />
          <button 
            @click="handleSend" 
            :disabled="!inputMessage.trim() || isLoading" 
            class="send-button"
            title="보내기"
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
.chatbot-wrapper {
  position: relative;
  width: 100%;
  height: 100%;
  background-color: white;
  overflow: hidden;
}

.messages-scroll-area {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  overflow-y: auto;
  overflow-x: hidden;
  padding-bottom: 160px; /* 입력창과 여유 공간 */
  scroll-behavior: smooth;
}

.messages-scroll-area::-webkit-scrollbar {
  width: 6px;
}

.messages-scroll-area::-webkit-scrollbar-thumb {
  background: #E5E7EB;
  border-radius: 10px;
}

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

.messages-list {
  max-width: 850px;
  margin: 0 auto;
  padding: 2.5rem 1rem;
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
  padding: 14px 22px;
  border-radius: 20px;
  font-size: 15px;
  line-height: 1.6;
  box-shadow: 0 4px 10px -2px rgba(0, 0, 0, 0.05);
  word-wrap: break-word;
  white-space: pre-wrap;
}

.message-bubble.user {
  background-color: #3B82F6;
  color: white;
  border-bottom-right-radius: 4px;
}

.message-bubble.assistant {
  background-color: #F3F4F6;
  color: #1F2937;
  border-bottom-left-radius: 4px;
  border: 1px solid #E5E7EB;
}

/* Typing Indicator Styling */
.typing-indicator-bubble {
  background-color: #F3F4F6;
  padding: 14px 22px;
  border-radius: 20px;
  border-bottom-left-radius: 4px;
  border: 1px solid #E5E7EB;
  box-shadow: 0 4px 10px -2px rgba(0, 0, 0, 0.05);
}

.typing-indicator {
  display: flex;
  gap: 4px;
  align-items: center;
  height: 14px;
}

.typing-indicator span {
  width: 6px;
  height: 6px;
  background-color: #9CA3AF;
  border-radius: 50%;
  display: block;
  animation: bounce 1s infinite ease-in-out;
}

.typing-indicator span:nth-child(2) { animation-delay: 0.2s; }
.typing-indicator span:nth-child(3) { animation-delay: 0.4s; }

@keyframes bounce {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-5px); opacity: 0.5; }
}

.typing-indicator-wrapper {
  display: flex;
  flex-direction: column;
  gap: 8px;
  align-items: flex-start;
}

.typing-status-text {
  font-size: 12px;
  color: #9CA3AF;
  margin-left: 4px;
  animation: pulse 2s infinite ease-in-out;
}

@keyframes pulse {
  0%, 100% { opacity: 0.6; }
  50% { opacity: 1; }
}

.input-fixed-bottom {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: white;
  border-top: 1px solid #F3F4F6;
  box-shadow: 0 -4px 15px rgba(0, 0, 0, 0.03);
  z-index: 10;
}

.input-container {
  max-width: 850px;
  margin: 0 auto;
  padding: 1.25rem 1rem 2rem 1rem;
}

.input-box {
  background-color: #F0F4F9;
  border-radius: 28px;
  display: flex;
  align-items: flex-end;
  padding: 0.6rem 1.25rem;
  border: 1px solid #E5E7EB;
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.05);
  transition: all 0.2s;
}

.input-box:focus-within {
  border-color: #3B82F6;
  background-color: white;
  box-shadow: 0 4px 15px rgba(59, 130, 246, 0.1);
}

.input-textarea {
  flex: 1;
  background: transparent;
  border: none;
  outline: none;
  padding: 0.6rem 0.5rem;
  font-size: 15px;
  line-height: 1.5;
  resize: none !important;
  max-height: 160px;
  font-family: inherit;
}

.send-button {
  flex-shrink: 0;
  padding: 0.6rem;
  margin-bottom: 0.2rem;
  color: #3B82F6;
  background: none;
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.send-button:disabled {
  color: #D1D5DB;
  cursor: not-allowed;
}

.send-button:not(:disabled):hover {
  transform: scale(1.1);
}

.disclaimer {
  font-size: 10px;
  text-align: center;
  color: #9CA3AF;
  margin-top: 0.75rem;
}
</style>
