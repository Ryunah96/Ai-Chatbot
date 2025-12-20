<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useChat } from '../../stores/chat'
import { 
  MessageSquare, 
  Plus, 
  Trash2, 
  Clock,
  ChevronLeft,
  ChevronRight
} from 'lucide-vue-next'

interface LayoutProps {
  currentPage: string 
  onNavigate: (page: string) => void 
  userData: any 
  onLogout: () => void 
}

const props = defineProps<LayoutProps>()
const router = useRouter()
const { sessions, currentSessionId, fetchSessions, setSessionId, deleteSession } = useChat()

const isSidebarCollapsed = ref(false)

// 초기 로드 시 세션 목록 가져오기
onMounted(() => {
  fetchSessions()
})

const handleNavigate = (id: string) => {
  props.onNavigate(id)
}

const startNewChat = () => {
    setSessionId('')
    props.onNavigate('chatbot')
}

const selectSession = (sessionId: string) => {
    setSessionId(sessionId)
    props.onNavigate('chatbot')
}
</script>

<template>
  <div class="flex h-screen overflow-hidden bg-white pt-[80px]">
    
    <aside 
      class="bg-[#F9FAFB] border-r border-gray-100 transition-all duration-300 ease-in-out flex flex-col z-20 shrink-0"
      :class="isSidebarCollapsed ? 'w-20' : 'w-72'"
    >
      <div v-if="props.currentPage === 'chatbot' && !isSidebarCollapsed" class="p-4 animate-in fade-in duration-500">
        <button 
          @click="startNewChat"
          class="w-full flex items-center gap-3 px-4 py-3 bg-white border border-gray-200 hover:bg-gray-50 text-gray-700 rounded-2xl transition-all shadow-sm group font-bold text-sm"
        >
          <Plus size="18" class="text-blue-600" />
          <span>새 대화 시작</span>
        </button>
      </div>

      <div v-if="props.currentPage === 'chatbot' && !isSidebarCollapsed" class="flex-1 flex flex-col min-h-0">
        <div class="px-6 py-2">
            <p class="text-[11px] font-bold text-gray-400 uppercase tracking-widest flex items-center gap-2">
                <Clock size="12" /> 최근 대화 기록
            </p>
        </div>
        <nav class="flex-1 overflow-y-auto px-3 py-1 scroll-hide">
            <div 
                v-for="session in sessions" 
                :key="session.session_id"
                @click="selectSession(session.session_id)"
                class="flex items-center gap-3 px-4 py-2.5 rounded-xl cursor-pointer hover:bg-gray-200/50 group transition-all mb-1 relative"
                :class="currentSessionId === session.session_id ? 'bg-blue-50 text-blue-600' : 'text-gray-600'"
            >
                <MessageSquare size="16" class="flex-shrink-0 opacity-50" :class="currentSessionId === session.session_id ? 'text-blue-600 opacity-100' : ''" />
                
                <p class="flex-1 text-sm truncate font-medium">
                  {{ session.last_query || session.first_query || '새 대화' }}
                </p>

                <button 
                    @click.stop="deleteSession(session.session_id)"
                    class="opacity-0 group-hover:opacity-100 p-1 text-gray-400 hover:text-red-500 transition-all"
                >
                    <Trash2 size="14" />
                </button>
            </div>
        </nav>
      </div>

      <div class="p-4 border-t border-gray-100 bg-[#F9FAFB] mt-auto">
        <div v-if="!isSidebarCollapsed" class="flex items-center gap-3 px-2 mb-4 animate-in fade-in">
          <div class="w-10 h-10 rounded-full bg-blue-600 flex items-center justify-center text-white font-bold shadow-sm">
            {{ props.userData.name ? props.userData.name[0] : 'U' }}
          </div>
          <div class="flex-1 min-w-0">
            <p class="text-sm font-bold text-gray-900 truncate">{{ props.userData.name }}</p>
            <p class="text-xs text-gray-500 truncate">SSAFY Student</p>
          </div>
        </div>

        <button 
          @click="isSidebarCollapsed = !isSidebarCollapsed"
          class="w-full h-10 flex items-center justify-center text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-lg transition-all"
        >
          <ChevronLeft v-if="!isSidebarCollapsed" size="20" />
          <ChevronRight v-else size="20" />
        </button>
      </div>
    </aside>

    <main class="flex-1 overflow-hidden bg-white relative">
      <div class="w-full h-full flex flex-col">
         <slot />
      </div>
    </main>
  </div>
</template>

<style scoped>
.scroll-hide::-webkit-scrollbar { display: none; }
.scroll-hide { -ms-overflow-style: none; scrollbar-width: none; }

@keyframes fade-in {
  from { opacity: 0; }
  to { opacity: 1; }
}
.animate-in { animation-fill-mode: both; }
.fade-in { animation-name: fade-in; animation-duration: 0.5s; }
</style>