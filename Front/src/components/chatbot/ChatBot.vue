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
  
  inputMessage.value = ''
  
  const userMsg = {
    id: 'user_' + Date.now(),
    text: text,
    isUser: true
  }
  messages.value = [...messages.value, userMsg]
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
        <div 
          ref="scrollContainer"
          class="flex-1 overflow-y-auto px-4 pt-8 pb-32 custom-scrollbar scroll-smooth"
        >
          <!-- State 1: New Chat (Messages = 0) -->
          <!-- Goal: Text at ~60% height, Input directly below (conceptually) -->
          <div v-if="messages.length === 0" class="flex-1 flex flex-col h-full animate-in fade-in slide-in-from-bottom duration-1000">
            <!-- Spacer to push content down to ~55-60% -->
            <!-- Using flex-grow with a high value on top spacer pushes content down -->
            <div class="flex-grow-[3] basis-auto"></div>
            
            <div class="flex flex-col items-center w-full mb-10">
                <!-- Text Area (No Robot Image) -->
                <div class="text-center space-y-2">
                  <h1 class="text-3xl font-bold text-gray-800">
                    안녕하세요, {{ user.name }}님
                  </h1>
                  <p class="text-2xl font-medium text-gray-500">
                    무엇을 도와드릴까요?
                  </p>
                </div>
            </div>

            <!-- Bottom Spacer to balance against the fixed input area -->
            <!-- Input is absolute bottom-6 (approx 80px height including padding). -->
            <!-- We leave some space so text doesn't overlap input -->
            <div class="flex-grow-[1] basis-auto h-24"></div>
          </div>

          <!-- State 2: Active Chat (Messages >= 1) -->
          <div v-else class="space-y-6 flex flex-col pb-4">
            <div 
              v-for="msg in messages" 
              :key="msg.id" 
              class="flex w-full animate-in fade-in duration-300"
              :class="msg.isUser ? 'justify-end' : 'justify-start'"
            >
              <!-- Message Wrapper (No Avatar for Bot) -->
              <div class="flex gap-3 max-w-[80%]" :class="msg.isUser ? 'flex-row-reverse' : 'flex-row'">
                
                <!-- Avatar (User Only) -->
                <div v-if="msg.isUser" class="flex-shrink-0 mt-1">
                  <div class="w-8 h-8 rounded-lg bg-[var(--primary-blue)] flex items-center justify-center text-white text-xs font-bold shadow-sm">
                    {{ user.name[0] }}
                  </div>
                </div>

                <!-- Bubble -->
                <div 
                  class="px-5 py-3 rounded-2xl text-[16px] leading-relaxed shadow-sm break-all"
                  :class="msg.isUser 
                    ? 'bg-[var(--primary-blue)] text-white rounded-tr-none' 
                    : 'bg-white text-gray-800 border border-gray-100 rounded-tl-none shadow-sm'"
                >
                  <p class="whitespace-pre-wrap">{{ msg.text }}</p>
                  <!-- Support for images from user or bot (Strict Size: 240px as requested) -->
                  <div v-if="msg.text.includes('msg_image')" class="mt-2">
                    <img src="https://via.placeholder.com/150" alt="content" class="rounded-lg border border-gray-200" />
                  </div>
                </div>
              </div>
            </div>

            <!-- Loading Indicator (No Avatar) -->
            <div v-if="isLoading" class="flex justify-start animate-in fade-in w-full">
               <div class="bg-white px-4 py-2 rounded-2xl rounded-tl-none border border-gray-100 shadow-sm">
                  <div class="flex gap-1.5 items-center h-6">
                    <div class="w-1.5 h-1.5 rounded-full bg-gray-400 animate-bounce"></div>
                    <div class="w-1.5 h-1.5 rounded-full bg-gray-400 animate-bounce delay-100"></div>
                    <div class="w-1.5 h-1.5 rounded-full bg-gray-400 animate-bounce delay-200"></div>
                  </div>
               </div>
            </div>
          </div>
        </div>

        <!-- Footer Action Area (Strict Fixed Bottom of Central Area) -->
        <div class="absolute bottom-6 left-0 right-0 px-4 z-20">
             
             <!-- Note: New Chat Floating Button Removed as per 'Text + Input' structure request -->

             <!-- Input Box -->
             <div class="bg-[#F0F4F9] rounded-[32px] p-2 pr-3 shadow-inner border border-transparent focus-within:bg-white focus-within:shadow-lg focus-within:border-blue-100 transition-all duration-300">
               <form @submit.prevent="handleSend" class="flex items-end gap-2">
                 <textarea 
                   v-model="inputMessage"
                   rows="1"
                   @input="e => { (e.target as any).style.height = 'auto'; (e.target as any).style.height = (e.target as any).scrollHeight + 'px' }"
                   @keydown.enter.prevent="handleSend"
                   placeholder="Gemini 3에게 물어보기" 
                   class="flex-1 bg-transparent border-none py-3 px-5 focus:ring-0 text-[15px] text-gray-700 placeholder-gray-400 resize-none max-h-32 overflow-y-auto custom-scrollbar leading-relaxed"
                   :disabled="isLoading"
                 ></textarea>
                 <button 
                   type="submit" 
                   :disabled="!inputMessage.trim() || isLoading"
                   class="w-10 h-10 mb-1 bg-transparent hover:bg-gray-200 text-gray-500 rounded-full transition-all flex items-center justify-center flex-shrink-0"
                 >
                   <Send size="20" :class="{ 'text-[var(--primary-blue)]': inputMessage.trim() }" />
                 </button>
               </form>
             </div>
             
             <p class="text-[10px] text-gray-400 text-center font-medium mt-2">
               SSAFY AI는 실수를 할 수 있습니다. 중요한 정보는 확인이 필요합니다.
             </p>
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
