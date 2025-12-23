<script setup lang="ts">
import { ref, watch, nextTick, onMounted } from 'vue'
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

onMounted(async () => {
    await fetchSessions()
})

const handleSend = async () => {
  const text = inputMessage.value.trim()
  if (!text || isLoading.value) return

  messages.value.push({ role: 'user', content: text })
  inputMessage.value = ''
  isLoading.value = true
  scrollToBottom()
  try {
    // 1. Fetch를 사용하여 스트리밍 요청 (인증 토큰 직접 전달)
    const token = localStorage.getItem('accessToken')
    const apiUrl = 'http://localhost:8000/api'
    const response = await fetch(`${apiUrl}/chatbot/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify({
        query: text,
        session_id: currentSessionId.value || undefined,
      })
    })

    if (!response.ok) throw new Error('네트워크 응답이 올바르지 않습니다.')

    const assistantMessage = ref<{ role: 'assistant', content: string }>({ role: 'assistant', content: '' })
    messages.value.push(assistantMessage.value)

    // 3. ReadableStream 처리
    const reader = response.body?.getReader()
    const decoder = new TextDecoder()
    
    if (reader) {
      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        
        const chunk = decoder.decode(value, { stream: true })
        // 사용자 요청대로 속도를 살짝 조절하기 위해 
        // 한 글자씩 끊어서 출력하는 효과 (chunk가 여러 글자일 수 있음)
        for (const char of chunk) {
          assistantMessage.value.content += char
          // 가독성을 위한 자동 스크롤
          scrollToBottom()
          // 속도 최적화: 20ms -> 5ms로 단축 (늘어지는 느낌 방지)
          await new Promise(resolve => setTimeout(resolve, 5))
        }
      }
    }


    // 2. 세션 ID 동기화 (헤더에서 추출) - 스트리밍 완료 후 동기화하여 메시지 초기화 방지
    const sessionId = response.headers.get('X-Session-ID')
    if (sessionId && !currentSessionId.value) {
      setSessionId(sessionId)
    }

    await fetchSessions() 
  } catch (err) {
    console.error("스트리밍 오류:", err)
    messages.value.push({ role: 'assistant', content: `죄송합니다. 오류가 발생했습니다: ${err.message}` })
  } finally {
    isLoading.value = false
    scrollToBottom()
  }
}

const onKeydown = (e: KeyboardEvent) => {
  // Enter to send, Shift+Enter for newline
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
          <p class="text-xl text-gray-400">SSAFY ALPHA 챗봇</p>
        </div>
      </div>

      <div v-else class="messages-list">
        <div v-for="(m, i) in messages" :key="i" class="message-item" :class="m.role">
          <div class="message-bubble" :class="m.role">
            {{ m.content }}
          </div>
        </div>

        <!-- 타이핑 인디케이터 -->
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
  /* Layout.vue 내부에서 올바르게 위치하도록 absolute 사용 */
  position: absolute;
  top: 0;
  left: 0;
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
  padding: 2rem 1rem 0 1rem; /* 상단 여백 추가 */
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
  /* 줄바꿈 및 긴 단어 처리 추가 */
  white-space: pre-wrap;
  word-break: break-all;
}

.message-bubble.user {
  background-color: #3B82F6;
  color: white;
}

.message-bubble.assistant {
  background-color: #F3F4F6;
  color: #1F2937;
}

/* Typing Indicator Styling */
.typing-indicator-bubble {
  background-color: #F3F4F6;
  padding: 12px 20px;
  border-radius: 20px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.08);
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
  font-size: 11px;
  color: #9CA3AF;
  margin-left: 4px;
  animation: pulse 2s infinite ease-in-out;
}

@keyframes pulse {
  0%, 100% { opacity: 0.6; }
  50% { opacity: 1; }
}

.input-fixed-bottom {
  position: fixed;
  bottom: 0;
  /* Layout.vue의 사이드바 너비를 고려한 left 설정 */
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
