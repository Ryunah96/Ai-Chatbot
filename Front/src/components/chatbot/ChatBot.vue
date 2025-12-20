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
const textareaRef = ref<HTMLTextAreaElement | null>(null)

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
    
    // layout.vue의 사이드바 기록 업데이트를 위해 호출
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
  <div class="flex flex-col w-full h-full bg-white relative overflow-hidden">
    
    <div v-if="messages.length > 0" ref="scrollContainer" class="flex-1 overflow-y-auto px-4">
      <div class="max-w-3xl mx-auto py-8 space-y-6">
        <div v-for="(m, i) in messages" :key="i" class="flex" :class="m.role === 'user' ? 'justify-end' : 'justify-start'">
          <div class="max-w-[80%] px-5 py-3 rounded-2xl text-sm leading-relaxed shadow-sm" 
               :class="m.role === 'user' ? 'bg-blue-600 text-white rounded-tr-none' : 'bg-[#F0F4F9] text-gray-800 rounded-tl-none'">
            {{ m.content }}
          </div>
        </div>
      </div>
    </div>

    <div v-else class="flex-1 flex flex-col items-center">
      <div class="flex-[1.5]"></div> 
      
      <div class="w-full max-w-3xl mx-auto px-4 pb-[15vh]">
        <div class="text-center mb-10">
          <h1 class="text-4xl font-bold text-gray-800 mb-2">무엇을 도와드릴까요?</h1>
          <p class="text-xl text-gray-400">SSAFY AI 챗봇</p>
        </div>
        
        <div class="bg-[#F0F4F9] rounded-[28px] flex items-end px-5 py-3 shadow-sm border border-transparent focus-within:border-gray-300 transition-all">
          <textarea
            ref="textareaRef"
            v-model="inputMessage"
            rows="1"
            class="flex-1 bg-transparent py-2 text-lg outline-none custom-textarea"
            placeholder="메시지를 입력하세요"
            @keydown="onKeydown"
            @input="e => autoResize(e.target as HTMLTextAreaElement)"
          />
          <button @click="handleSend" :disabled="!inputMessage.trim() || isLoading" class="ml-2 p-2 text-blue-600">
            <Send size="24" />
          </button>
        </div>
        <p class="text-[11px] text-center text-gray-400 mt-4">중요한 정보는 한 번 더 확인하세요.</p>
      </div>
    </div>

    <div v-if="messages.length > 0" class="w-full pb-6 px-4">
      <div class="max-w-3xl mx-auto">
        <div class="bg-[#F0F4F9] rounded-[28px] flex items-end px-4 py-2 border border-transparent focus-within:border-gray-200 shadow-sm">
          <textarea
            v-model="inputMessage"
            rows="1"
            class="flex-1 bg-transparent py-3 px-2 text-base outline-none custom-textarea"
            placeholder="메시지를 입력하세요"
            @keydown="onKeydown"
            @input="e => autoResize(e.target as HTMLTextAreaElement)"
          />
          <button @click="handleSend" :disabled="!inputMessage.trim() || isLoading" class="mb-1.5 p-2 text-blue-600">
            <Send size="22" />
          </button>
        </div>
      </div>
    </div>

  </div>
</template>

<style scoped>
/* 마우스 조절 핸들 완전히 제거 */
.custom-textarea {
  resize: none !important;
  border: none;
  box-shadow: none;
}

/* 스크롤바 디자인 */
.overflow-y-auto::-webkit-scrollbar { width: 5px; }
.overflow-y-auto::-webkit-scrollbar-thumb { background: #E5E7EB; border-radius: 10px; }
</style>