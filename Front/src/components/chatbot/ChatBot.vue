<script setup lang="ts">
import { ref, onMounted, nextTick, watch } from 'vue'
import { useAuth } from '../../stores/auth'
import { useChat } from '../../stores/chat'
import api from '../../api'
import { 
  Send, Calendar, BarChart3, Users, Code, 
  Menu, Plus, Settings, MessageSquare, 
  PanelLeftClose, PanelLeftOpen, Trash2, PlusCircle
} from 'lucide-vue-next'

const props = defineProps<{
  userData?: {
    studentId: number | string
    name: string
  }
}>()

const { currentUser } = useAuth()
const { currentSessionId, sessions, fetchSessions, setSessionId, deleteSession } = useChat()

const user = ref({
  name: props.userData?.name || currentUser.value?.name || 'Guest',
  studentId: props.userData?.studentId || currentUser.value?.studentId || ''
})

watch(() => [props.userData, currentUser.value], ([newProps, newAuth]) => {
  if (newProps) {
    user.value = { name: (newProps as any).name, studentId: (newProps as any).studentId }
  } else if (newAuth) {
    user.value = { name: (newAuth as any).name, studentId: (newAuth as any).studentId }
  }
}, { immediate: true, deep: true })

const isSidebarOpen = ref(true)
const messages = ref<any[]>([])
const inputMessage = ref('')
const isLoading = ref(false)
const scrollContainer = ref<HTMLElement | null>(null)
const loadingMessage = ref('답변을 생성하고 있습니다...')

const loadingMessages = [
  "답변을 생성하고 있습니다...",
  "정확한 정보를 찾고 있습니다...",
  "잠시만 기다려주세요...",
  "열심히 생각하고 있어요...",
  "거의 다 됐입니다...",
  "됐어요!!!"
]

const scrollToBottom = async () => {
  await nextTick()
  if (scrollContainer.value) {
    scrollContainer.value.scrollTo({
      top: scrollContainer.value.scrollHeight,
      behavior: 'smooth'
    })
  }
}

const loadMessages = async (sessionId: string) => {
  if (!sessionId) {
    messages.value = []
    inputPositionState.value = 'empty' // Reset state for new chat
    return
  }
  
  try {
    const response = await api.get(`/chat/session/${sessionId}/`)
    const history = response.data
    const formatted = []
    for (const item of history) {
      formatted.push({ id: Math.random(), text: item.query, isUser: true })
      formatted.push({ id: Math.random(), text: item.response, isUser: false })
    }
    messages.value = formatted
    inputPositionState.value = 'active' // Set to active if loading existing session
    scrollToBottom()
  } catch (error) {
    console.error('Failed to load messages:', error)
  }
}

watch(currentSessionId, (newId) => {
  loadMessages(newId)
}, { immediate: true })

onMounted(() => {
  fetchSessions()
})

const handleSend = async () => {
  const text = inputMessage.value.trim()
  if (!text || isLoading.value) return
  
  // 1. Transition Logic
  if (inputPositionState.value === 'empty') {
    inputPositionState.value = 'animating'
    
    // Wait for animation frame or timeout to ensure 'active' state renders
    // We wait for the animation (700ms) then switch to 'active'.
    
    setTimeout(() => {
        inputPositionState.value = 'active'
        scrollToBottom()
        nextTick(() => inputTextArea.value?.focus())
    }, 700) // Match CSS transition duration strictly
  }

  inputMessage.value = ''
  
  // Resize textarea reset
  if (inputTextArea.value) {
      inputTextArea.value.style.height = 'auto'
  }

  const userMsg = {
    id: 'user_' + Date.now(),
    text: text,
    isUser: true
  }
  messages.value = [...messages.value, userMsg]
  
  // Scroll Logic
  scrollToBottom()
  
  isLoading.value = true
  let msgIndex = 0
  loadingMessage.value = loadingMessages[0]
  const interval = setInterval(() => {
    msgIndex = (msgIndex + 1) % loadingMessages.length
    loadingMessage.value = loadingMessages[msgIndex]
  }, 2000)

  try {
    const response = await api.post('/chatbot/', {
      query: text,
      student_id: user.value.studentId,
      session_id: currentSessionId.value || `session_${Date.now()}`
    })

    if (!currentSessionId.value && response.data.session_id) {
        setSessionId(response.data.session_id)
    }

    const botMsg = {
      id: 'bot_' + Date.now(),
      text: response.data.response,
      isUser: false
    }
    messages.value = [...messages.value, botMsg]
    fetchSessions()
  } catch (error) {
    console.error('Chat error:', error)
    messages.value = [...messages.value, {
      id: 'error_' + Date.now(),
      text: "죄송합니다. 오류가 발생했습니다.",
      isUser: false
    }]
  } finally {
    isLoading.value = false
    clearInterval(interval)
    scrollToBottom()
  }
}

const startNewChat = () => {
  setSessionId('')
  messages.value = []
}

const changeSession = (sessionId: string) => {
  setSessionId(sessionId)
}

const handleDeleteSession = async (sessionId: string) => {
  if (confirm('이 대화를 삭제하시겠습니까?')) {
    await deleteSession(sessionId)
  }
}

</script>

<template>
  <div class="flex h-[calc(100vh-80px)] mt-[80px] bg-white overflow-hidden font-pretendard">
    <!-- Sidebar (Toggleable & Animated) -->
    <aside 
      :class="[
        'bg-[#F0F4F9] transition-all duration-300 ease-in-out flex flex-col z-30',
        isSidebarOpen ? 'w-72' : 'w-20'
      ]"
    >
      <div class="p-4 flex items-center justify-between">
        <button 
          @click="isSidebarOpen = !isSidebarOpen"
          class="p-2 hover:bg-gray-200 rounded-full transition-colors"
          title="사이드바 토글"
        >
          <Menu v-if="!isSidebarOpen" size="24" class="text-gray-600" />
          <PanelLeftClose v-else size="24" class="text-gray-600" />
        </button>
      </div>

      <!-- New Chat Button (Sidebar) -->
      <div class="px-3 mb-6">
        <button 
          @click="startNewChat"
          :class="[
            'flex items-center gap-3 bg-white hover:bg-gray-50 text-gray-700 py-3 rounded-2xl shadow-sm transition-all border border-gray-100 w-full',
            isSidebarOpen ? 'px-4' : 'px-0 justify-center'
          ]"
        >
          <Plus size="20" class="text-[var(--primary-blue)]" />
          <span v-if="isSidebarOpen" class="font-semibold text-sm">새 대화</span>
        </button>
      </div>

      <!-- Recent Chats -->
      <div class="flex-1 overflow-y-auto px-3 space-y-1 custom-scrollbar">
        <div v-if="isSidebarOpen" class="px-4 text-[11px] font-bold text-gray-500 uppercase tracking-widest mb-2 mt-6">대화 기록</div>
        
        <div v-if="sessions.length === 0 && isSidebarOpen" class="px-4 py-8 text-center text-xs text-gray-400">
          최근 대화가 없습니다
        </div>

        <div v-for="session in sessions" :key="session.session_id" class="group relative">
          <button 
            @click="changeSession(session.session_id)"
            :class="[
              'w-full flex items-center gap-3 p-3 rounded-xl transition-all text-left',
              currentSessionId === session.session_id 
                ? 'bg-blue-50 text-[var(--primary-blue)]' 
                : 'hover:bg-gray-200 text-gray-600'
            ]"
          >
            <MessageSquare size="18" class="flex-shrink-0" />
            <span v-if="isSidebarOpen" class="text-sm truncate font-medium flex-1">
              {{ session.last_query || '대화 내용 없음' }}
            </span>
          </button>
          
          <button 
            v-if="isSidebarOpen"
            @click.stop="handleDeleteSession(session.session_id)"
            class="absolute right-2 top-1/2 -translate-y-1/2 p-2 opacity-0 group-hover:opacity-100 hover:text-red-500 transition-all"
          >
            <Trash2 size="14" />
          </button>
        </div>
      </div>

      <!-- Footer Settings -->
      <div class="p-3 border-t border-gray-200">
        <button 
          class="w-full flex items-center gap-3 p-3 rounded-xl hover:bg-gray-200 text-gray-600 transition-all"
          :class="{ 'justify-center': !isSidebarOpen }"
        >
          <Settings size="20" />
          <span v-if="isSidebarOpen" class="text-sm font-medium">설정</span>
        </button>
      </div>
    </aside>

    <!-- Main Chat Area (Centered Content) -->
    <main class="flex-1 flex flex-col bg-white overflow-hidden relative">
      <!-- Central Container (Strict 720px limit) -->
      <div class="w-full max-w-[720px] mx-auto h-full flex flex-col relative">
        
        <!-- Scrollable Messages Area -->
        <!-- MESSAGES CONTAINER -->
        <div 
            ref="scrollContainer"
            class="flex-1 overflow-y-auto px-4 custom-scrollbar scroll-smooth w-full"
        >
            <div class="max-w-3xl mx-auto w-full py-8 min-h-full flex flex-col">
                
                <!-- Welcome Message (Only in Empty State) -->
                <div v-if="messages.length === 0" class="flex-1 flex flex-col items-center justify-center -mt-20 select-none pointer-events-none">
                    <div class="bg-white p-4 rounded-full mb-6 shadow-sm border border-gray-100">
                        <div class="w-10 h-10 rounded-full bg-gradient-to-tr from-blue-500 to-indigo-600 flex items-center justify-center text-white">
                           <span class="font-bold text-lg">AI</span>
                        </div>
                    </div>
                    <div class="text-2xl font-bold text-gray-800 mb-2">무엇을 도와드릴까요?</div>
                    <div class="text-gray-500">SSAFY AI 챗봇이 도와드립니다.</div>
                </div>

                <!-- Messages List -->
                <div v-else class="space-y-6 pb-4">
                    <div 
                       v-for="msg in messages" 
                       :key="msg.id"
                       class="flex gap-4 w-full animate-in fade-in duration-300"
                       :class="msg.isUser ? 'justify-end' : 'justify-start'"
                    >
                       <!-- Bot Avatar -->
                       <div v-if="!msg.isUser" class="shrink-0 w-8 h-8 rounded-full bg-gradient-to-tr from-blue-500 to-indigo-600 flex items-center justify-center text-white text-xs mt-1 shadow-sm">
                           AI
                       </div>
                       
                       <!-- Message Bubble -->
                       <div 
                         class="max-w-[75%] px-5 py-3.5 rounded-2xl text-[15px] leading-relaxed shadow-sm whitespace-pre-wrap break-words"
                         :class="msg.isUser 
                           ? 'bg-[var(--primary-blue)] text-white rounded-tr-sm' 
                           : 'bg-white border border-gray-200 text-gray-800 rounded-tl-sm'"
                       >
                           {{ msg.text }}
                           <!-- Image Support -->
                           <div v-if="msg.text.includes('msg_image')" class="mt-2">
                               <img src="https://via.placeholder.com/150" alt="content" class="rounded-lg border border-gray-200" />
                           </div>
                       </div>
                    </div>

                    <!-- Loading Indicator -->
                    <div v-if="isLoading" class="flex gap-4 justify-start w-full animate-in fade-in">
                        <div class="shrink-0 w-8 h-8 rounded-full bg-gradient-to-tr from-blue-500 to-indigo-600 flex items-center justify-center text-white text-xs mt-1 shadow-sm">
                           AI
                        </div>
                        <div class="bg-white border border-gray-200 px-4 py-3 rounded-2xl rounded-tl-sm shadow-sm flex items-center gap-1.5">
                            <div class="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce"></div>
                            <div class="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce delay-100"></div>
                            <div class="w-1.5 h-1.5 bg-gray-400 rounded-full animate-bounce delay-200"></div>
                        </div>
                    </div>
                </div>

            </div>
        </div>

        <!-- INPUT AREA (Container) -->
        <div 
           :class="[
             'w-full max-w-3xl mx-auto px-4 z-40',
             inputPositionState === 'empty' ? 'absolute top-[55%] left-1/2 -translate-x-1/2' : '',
             inputPositionState === 'animating' ? 'absolute top-[55%] left-1/2 -translate-x-1/2 transition-transform duration-700 ease-[cubic-bezier(0.25,1,0.5,1)] translate-y-[40vh]' : '',
             inputPositionState === 'active' ? 'relative mb-6' : ''
           ]"
        >
             <div class="relative bg-white rounded-[26px] shadow-[0_0_15px_rgba(0,0,0,0.08)] border border-gray-200 focus-within:shadow-xl focus-within:border-blue-300 transition-all duration-300 overflow-hidden">
                 <textarea
                   ref="inputTextArea"
                   v-model="inputMessage"
                   @keydown="handleKeydown"
                   @input="e => { (e.target as any).style.height = 'auto'; (e.target as any).style.height = Math.min((e.target as any).scrollHeight, 200) + 'px' }"
                   placeholder="Gemini 3에게 물어보기" 
                   rows="1"
                   class="w-full max-h-[200px] py-4 pl-5 pr-12 resize-none outline-none text-gray-700 text-[15px] leading-relaxed custom-scrollbar placeholder:text-gray-400 bg-transparent"
                 ></textarea>
                 
                 <button 
                   @click="handleSend"
                   :disabled="!inputMessage.trim() || isLoading"
                   class="absolute right-2 bottom-2 p-2 rounded-full transition-colors disabled:opacity-30 disabled:cursor-not-allowed"
                   :class="inputMessage.trim() ? 'bg-[var(--primary-blue)] text-white hover:bg-blue-600' : 'bg-gray-100 text-gray-400'"
                 >
                    <Send size="18" />
                 </button>
             </div>
             
             <!-- Footer Info -->
             <div class="text-center mt-3" :class="{'opacity-0': inputPositionState !== 'empty' && inputPositionState !== 'active'}">
                <p class="text-[11px] text-gray-400">SSAFY AI는 실수를 할 수 있습니다.</p>
             </div>
        </div>

      </div>
    </main>
  </div>
</template>

<style scoped>
.font-pretendard { font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; }

.custom-scrollbar::-webkit-scrollbar { width: 6px; }
.custom-scrollbar::-webkit-scrollbar-track { background: transparent; }
.custom-scrollbar::-webkit-scrollbar-thumb { background: #E5E7EB; border-radius: 10px; }
.custom-scrollbar::-webkit-scrollbar-thumb:hover { background: #D1D5DB; }

@keyframes fade-in { from { opacity: 0; } to { opacity: 1; } }
@keyframes slide-in-from-bottom { from { transform: translateY(20px); opacity: 0; } to { transform: translateY(0); opacity: 1; } }

.animate-in { animation: fade-in 0.4s ease-out; }
.slide-in-from-bottom { animation: slide-in-from-bottom 0.6s cubic-bezier(0.16, 1, 0.3, 1); }

.delay-100 { animation-delay: 100ms; }
.delay-200 { animation-delay: 200ms; }

/* Enforce max image size in chat */
.chat-image-container img, 
.whitespace-pre-wrap img { 
  max-width: 150px !important; 
  height: auto; 
  border-radius: 8px; 
}

/* Strictly constrain avatar images to prevent them becoming huge if classes fail */
.w-8 img, .w-6 img {
  width: 100% !important;
  height: 100% !important;
  max-width: none !important;
  object-fit: cover;
}
</style>
