<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { useAuth } from '../../stores/auth'
import api from '../../api'
import { Send, Trash2, Plus, User } from 'lucide-vue-next'

const props = defineProps<{
  userData: {
    studentId: number | string
    name: string
  }
}>()

const { currentUser } = useAuth()

const messages = ref<any[]>([])
const inputMessage = ref('')
const isLoading = ref(false)
const chatContainer = ref<HTMLElement | null>(null)
const sessions = ref<any[]>([])
const currentSessionId = ref<string>('')
const loadingMessage = ref('답변을 생성하고 있습니다...')
let loadingInterval: any = null

const loadingMessages = [
  "답변을 생성하고 있습니다...",
  "정확한 정보를 찾고 있습니다...",
  "잠시만 기다려주세요...",
  "열심히 생각하고 있어요...",
  "거의 다 됐습니다..."
]

const generateSessionId = () => {
  return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9)
}

const scrollToBottom = async () => {
  await nextTick()
  if (chatContainer.value) {
    chatContainer.value.scrollTop = chatContainer.value.scrollHeight
  }
}

const loadSessions = async () => {
  if (!props.userData.studentId) return
  try {
    const response = await api.get(`/chat/history/${props.userData.studentId}/`)
    sessions.value = response.data
  } catch (error) {
    console.error('Failed to load sessions:', error)
  }
}

const deleteSession = async (sessionId: string) => {
  if (!confirm('이 대화를 삭제하시겠습니까?')) return
  
  try {
    await api.delete(`/chat/session/delete/${sessionId}/`)
    sessions.value = sessions.value.filter(s => s.session_id !== sessionId)
    if (currentSessionId.value === sessionId) {
      startNewChat()
    }
  } catch (error) {
    console.error('Failed to delete session:', error)
  }
}

const selectSession = async (session: any) => {
  try {
    const response = await api.get(`/chat/session/${session.session_id}/`)
    const history = response.data
    
    currentSessionId.value = session.session_id
    messages.value = []
    
    for (const item of history) {
      messages.value.push({
        id: Date.now() + Math.random(),
        text: item.query,
        isUser: true
      })
      messages.value.push({
        id: Date.now() + Math.random(),
        text: item.response,
        isUser: false
      })
    }
    
    scrollToBottom()
  } catch (error) {
    console.error('Failed to load session:', error)
  }
}

const startNewChat = () => {
  currentSessionId.value = generateSessionId()
  messages.value = []
}

const handleSend = async () => {
  const text = inputMessage.value.trim()
  if (!text || isLoading.value) return

  console.log('Sending message:', text)
  
  // Clear input first
  inputMessage.value = ''

  // Add user message
  const userMsg = {
    id: 'user_' + Date.now(),
    text: text,
    isUser: true
  }
  messages.value = [...messages.value, userMsg]
  console.log('User message added:', userMsg)
  console.log('Current messages:', messages.value)
  
  scrollToBottom()
  scrollToBottom()
  isLoading.value = true
  
  // Start loading message cycle
  let msgIndex = 0
  loadingMessage.value = loadingMessages[0]
  loadingInterval = setInterval(() => {
    msgIndex = (msgIndex + 1) % loadingMessages.length
    loadingMessage.value = loadingMessages[msgIndex]
  }, 2000)

  try {
    const response = await api.post('/chatbot/', {
      query: text,
      student_id: props.userData.studentId,
      session_id: currentSessionId.value
    })

    console.log('Bot response received:', response.data.response)

    // Add bot response
    const botMsg = {
      id: 'bot_' + Date.now(),
      text: response.data.response,
      isUser: false
    }
    messages.value = [...messages.value, botMsg]
    console.log('Bot message added:', botMsg)
    
    await loadSessions()
    
  } catch (error) {
    console.error('Chat error:', error)
    messages.value = [...messages.value, {
      id: 'error_' + Date.now(),
      text: "죄송합니다. 오류가 발생했습니다.",
      isUser: false
    }]
  } finally {
    isLoading.value = false
    if (loadingInterval) {
      clearInterval(loadingInterval)
      loadingInterval = null
    }
    scrollToBottom()
  }
}

onMounted(() => {
  currentSessionId.value = generateSessionId()
  loadSessions()
  console.log('ChatBot mounted, sessionId:', currentSessionId.value)
})
</script>

<template>
  <div class="flex gap-4 h-[700px] max-w-7xl mx-auto">
    
    <!-- Sidebar -->
    <div class="w-64 bg-gradient-to-b from-gray-50 to-white rounded-xl shadow-lg border border-gray-200 flex flex-col">
      <div class="p-4 border-b border-gray-200">
        <button 
          @click="startNewChat"
          class="w-full flex items-center justify-center gap-2 px-4 py-2.5 bg-[#3396F4] text-white rounded-lg hover:bg-[#1976D2] transition-all shadow-md">
          <Plus size="18" />
          <span class="font-medium">새 대화</span>
        </button>
      </div>
      
      <div class="flex-1 overflow-y-auto p-3">
        <h3 class="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2 px-2">대화 기록</h3>
        <div v-if="sessions.length === 0" class="p-6 text-center text-gray-400 text-sm">
          대화 기록이 없습니다
        </div>
        <div v-else class="flex flex-col">
          <div 
            v-for="session in sessions" 
            :key="session.session_id"
            @click="selectSession(session)"
            class="p-4 bg-white rounded-xl cursor-pointer group relative border border-gray-200 hover:border-[#3396F4] hover:shadow-md transition-all mb-6 last:mb-0"
          >
            <p class="text-sm font-medium text-gray-800 truncate pr-6">{{ session.first_query }}</p>
            <p class="text-xs text-gray-500 mt-1">{{ session.message_count }}개 메시지</p>
            <button 
              @click.stop="deleteSession(session.session_id)"
              class="absolute right-2 top-2 p-1.5 text-gray-400 hover:text-red-500 hover:bg-red-50 rounded opacity-0 group-hover:opacity-100 transition-all">
              <Trash2 size="14" />
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Chat Area -->
    <div class="flex-1 bg-white rounded-xl shadow-lg border border-gray-200 flex flex-col overflow-hidden">
      <!-- Header -->
      <div class="px-6 py-4 bg-[#3396F4] text-white">
        <h2 class="text-lg font-bold">💬 SSAFY AI 챗봇</h2>
        <p class="text-xs text-blue-100 mt-0.5">SSAFY 생활에 관한 궁금한 점을 물어보세요</p>
      </div>

      <!-- Messages -->
      <div 
        ref="chatContainer"
        class="flex-1 overflow-y-auto p-6 bg-gradient-to-b from-gray-50 to-white"
      >
        <!-- Welcome message -->
        <div v-if="messages.length === 0" class="text-center mt-20">
          <div class="w-10 h-10 mx-auto mb-4 flex items-center justify-center">
            <img src="/logo.png" alt="AI Avatar" class="max-w-full max-h-full object-contain" />
          </div>
          <p class="text-gray-600 font-medium">안녕하세요!</p>
          <p class="text-gray-400 text-sm mt-2">궁금한 점을 자유롭게 물어보세요</p>
        </div>
        
        <!-- Messages -->
        <div 
          v-for="msg in messages" 
          :key="msg.id" 
          class="flex mb-8 last:mb-0"
          :class="msg.isUser ? 'justify-end' : 'justify-start'"
        >
          <div class="flex items-start gap-2 max-w-[75%]">
            <!-- Avatar for bot messages -->
            <div v-if="!msg.isUser" class="rounded-full overflow-hidden flex-shrink-0 flex items-center justify-center bg-white mt-1 border border-gray-100" style="width: 32px; height: 32px; min-width: 32px;">
              <img src="/logo.png" alt="AI" class="w-full h-full object-contain p-0.5" />
            </div>
            
            <!-- Message bubble -->
            <div 
              class="px-4 py-3 rounded-2xl shadow-sm"
              :class="msg.isUser 
                ? 'bg-[#3396F4] text-white rounded-br-none' 
                : 'bg-white text-gray-800 border border-gray-200 rounded-bl-none'"
            >
              <p class="text-sm leading-relaxed whitespace-pre-wrap">{{ msg.text }}</p>
            </div>
            
            <!-- Avatar for user messages -->
            <div v-if="msg.isUser" class="rounded-full bg-[#3396F4] flex items-center justify-center text-white font-bold text-xs flex-shrink-0 mt-1 shadow-sm" style="width: 32px; height: 32px; min-width: 32px;">
              <span v-if="props.userData.name">{{ props.userData.name[0] }}</span>
              <User v-else size="18" />
            </div>
          </div>
        </div>

        <!-- Typing Indicator -->
        <div v-if="isLoading" class="flex justify-start">
          <div class="flex items-start gap-2">
            <div class="rounded-full overflow-hidden flex items-center justify-center bg-white mt-1 border border-gray-100" style="width: 32px; height: 32px; min-width: 32px;">
              <img src="/logo.png" alt="AI" class="w-full h-full object-contain p-0.5" />
            </div>
            <div class="bg-white px-4 py-3 rounded-2xl rounded-bl-none border border-gray-200 shadow-sm flex items-center gap-2">
              <div class="flex gap-1">
                <span class="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></span>
                <span class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 0.2s"></span>
                <span class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 0.4s"></span>
              </div>
              <span class="text-xs text-gray-500">{{ loadingMessage }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Input Area -->
      <div class="p-4 bg-gray-50 border-t border-gray-200">
        <form @submit.prevent="handleSend" class="flex gap-3">
          <input 
            v-model="inputMessage"
            type="text" 
            placeholder="메시지를 입력하세요..." 
            class="flex-1 px-4 py-3 text-sm border-2 border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-[#3396F4] focus:border-[#3396F4] bg-white"
            :disabled="isLoading"
          />
          <button 
            type="submit" 
            :disabled="!inputMessage.trim() || isLoading"
            class="px-6 py-3 bg-[#3396F4] text-white rounded-xl hover:bg-[#1976D2] disabled:bg-gray-300 disabled:cursor-not-allowed flex items-center gap-2 font-medium shadow-md transition-all"
          >
            <Send size="18" />
            <span>전송</span>
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<style scoped>
@keyframes bounce {
  0%, 80%, 100% { 
    transform: translateY(0);
  }
  40% { 
    transform: translateY(-5px);
  }
}

.animate-bounce {
  animation: bounce 1s infinite;
}

::-webkit-scrollbar {
  width: 6px;
}

::-webkit-scrollbar-track {
  background: transparent;
}

::-webkit-scrollbar-thumb {
  background: #cbd5e0;
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: #a0aec0;
}
</style>
