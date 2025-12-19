<script setup lang="ts">
import { ref, onMounted, nextTick, watch } from 'vue'
import { useAuth } from '../../stores/auth'
import api from '../../api'
import { Send, Trash2, Plus, User } from 'lucide-vue-next'

// ref / onMounted / nextTick	Vue 반응형 & DOM 업데이트 처리
// useAuth()	로그인한 유저 정보 가져옴
// api	Axios 기반 백엔드 API wrapper
// 아이콘들	UI 표시용


const props = defineProps<{
  userData: {
    studentId: number | string
    name: string
  }
}>()
// 부모에서 전달하는 로그인된 학생 정보 -> 메시지 전송 및 프로필 아이콘에 사용



const { currentUser, isLoggedIn } = useAuth()

const messages = ref<any[]>([])
const inputMessage = ref('')
const isLoading = ref(false)
const chatContainer = ref<HTMLElement | null>(null)
const sessions = ref<any[]>([])
const currentSessionId = ref<string>('')
const loadingMessage = ref('답변을 생성하고 있습니다...')

// messages	채팅방 대화 내용
// inputMessage	입력창 텍스트
// isLoading	응답 대기 여부
// chatContainer	채팅 스크롤 DOM
// sessions	세션(기록) 리스트
// currentSessionId	현재 대화 세션 ID
// loadingMessage	로딩 문구 텍스트

let loadingInterval: any = null

// 로딩 메시지 변경을 주기적으로 실행하기 위한 타이머 ID를 저장하는 변수
// 왜 null로 초기화? -> 아직 interval이 없다는 표시 -> 조건문에서 체크하기도 쉽고, 메모리 누수 방지 (쓰고 난 뒤 꼭 null로)
// 타임이 any인 이유? -> setInterval 함수의 리턴 타입이 브라우저와 Node 환경에서 서로 다르기 때문


const loadingMessages = [
  "답변을 생성하고 있습니다...",
  "정확한 정보를 찾고 있습니다...",
  "잠시만 기다려주세요...",
  "열심히 생각하고 있어요...",
  "거의 다 됐습니다...",
  "진짜 곧... 저 믿죠?...",
  "됐!!!!!",
  "됐어요!!!!!!!!"
]
// 그리고 setInterval로 2초마다 문구 변경 -> 사용자 체감 속도 향상

const generateSessionId = () => {
  return 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9)
}
// 고유한 세션 값 생성 -> (Date + 랜덤 문자열)


const scrollToBottom = async () => {
  await nextTick()
  if (chatContainer.value) {
    chatContainer.value.scrollTop = chatContainer.value.scrollHeight
  }
}
// 메시지 추가될 때마다 대화 끝으로 이동


const loadSessions = async () => {
  if (!isLoggedIn.value) return 

  try {
    const response = await api.get('/chat/history/')
    sessions.value = response.data
  } catch (error) {
    console.error('Failed to load sessions:', error)
  }
}
// 왼쪽 사이드바에 표시될 기록 목록 fetch (서버(백엔드)에 요청을 보내서 데이터를 가져옴)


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
// UI에서도 즉시 필터링해 제거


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
// DB 저장 구조가
// query -> response -> 반복이므로
// 메시지를 두 개씩 push


// 메시지 전송 & 챗봇 응답처리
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
// 유저 메시지를 화면에 먼저 렌더링
// 로딩 애니메이션 시작
// Chatbot API 호출
// 성공: Bot 메시지 추가
// 실패: 에러 메시지 표시
// 세션 목록 재로딩
// 스크롤 다운


onMounted(() => {
  if (!isLoggedIn.value) return 

  currentSessionId.value = generateSessionId()
  loadSessions()
  console.log('ChatBot mounted, sessionId:', currentSessionId.value)
})


watch(
  () => isLoggedIn.value,
  (loggedIn) => {
    if (loggedIn) {
      currentSessionId.value = generateSessionId()
      loadSessions()
    } else {
      messages.value = []
      sessions.value = []
    }
  },
  { immediate: true }
)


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
