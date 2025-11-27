<script setup>
import { ref, computed } from 'vue'
import ChatbotPage from './ChatbotPage.vue'
import MyPage from './MyPage.vue'
import AttendancePage from './AttendancePage.vue'
import EvaluationPage from './EvaluationPage.vue'
import AlgorithmPage from './AlgorithmPage.vue'
import SchedulePage from './SchedulePage.vue'

const props = defineProps({
  userInfo: {
    type: Object,
    required: true,
  },
})

const emit = defineEmits(['logout'])

const currentPage = ref('chatbot')
const isSidebarOpen = ref(true)
const theme = ref(localStorage.getItem('theme') || 'light')

const menuItems = [
  { id: 'chatbot', label: 'AI 챗봇' },
  { id: 'mypage', label: '마이페이지' },
  { id: 'attendance', label: '출결관리' },
  { id: 'evaluation', label: '평가관리' },
  { id: 'algorithm', label: '알고리즘관리' },
  { id: 'schedule', label: '일정관리' },
]

const isDark = computed(() => theme.value === 'dark')

function toggleTheme() {
  theme.value = isDark.value ? 'light' : 'dark'
  localStorage.setItem('theme', theme.value)
  document.documentElement.classList.toggle('dark', isDark.value)
}

function setPage(id) {
  currentPage.value = id
}

function handleLogout() {
  emit('logout')
}

function currentComponent() {
  switch (currentPage.value) {
    case 'mypage':
      return MyPage
    case 'attendance':
      return AttendancePage
    case 'evaluation':
      return EvaluationPage
    case 'algorithm':
      return AlgorithmPage
    case 'schedule':
      return SchedulePage
    default:
      return ChatbotPage
  }
}
</script>

<template>
  <div class="flex h-screen" :class="isDark ? 'bg-slate-900 text-slate-100' : 'bg-slate-50 text-slate-900'">
    <!-- Sidebar -->
    <aside
      class="flex flex-col transition-all border-r border-slate-200 bg-gradient-to-b from-blue-600 to-blue-700"
      :class="isSidebarOpen ? 'w-64' : 'w-16'"
    >
      <div class="flex items-center justify-between px-4 py-4 text-white">
        <div v-if="isSidebarOpen" class="flex flex-col">
          <span class="text-xs font-semibold uppercase tracking-[0.2em] text-blue-100">SSAFY</span>
          <span class="text-sm font-bold">AI Student Portal</span>
        </div>
        <button
          class="p-2 rounded-md hover:bg-blue-500/40 transition ml-auto"
          @click="isSidebarOpen = !isSidebarOpen"
        >
          <span class="sr-only">메뉴 열기/닫기</span>
          <span class="block w-5 h-[2px] bg-white mb-1"></span>
          <span class="block w-5 h-[2px] bg-white mb-1"></span>
          <span class="block w-5 h-[2px] bg-white"></span>
        </button>
      </div>

      <nav class="flex-1 p-2 space-y-1 text-sm">
        <button
          v-for="item in menuItems"
          :key="item.id"
          @click="setPage(item.id)"
          class="w-full flex items-center gap-3 px-3 py-3 rounded-lg transition-colors"
          :class="currentPage === item.id ? 'bg-blue-500 text-white' : 'text-blue-100 hover:bg-blue-500/50'"
        >
          <span
            class="inline-flex items-center justify-center w-7 h-7 rounded-full border border-blue-200/40 text-[10px] font-semibold"
          >
            {{ item.label[0] }}
          </span>
          <span v-if="isSidebarOpen">{{ item.label }}</span>
        </button>
      </nav>

      <div class="p-3 border-t border-blue-500/40 text-xs text-blue-100 space-y-2">
        <button
          type="button"
          class="w-full inline-flex items-center justify-between px-3 py-2 rounded-md bg-blue-500/40 hover:bg-blue-500/60 text-[11px]"
          @click="toggleTheme"
        >
          <span>테마 전환</span>
          <span>{{ isDark ? '다크' : '라이트' }}</span>
        </button>
        <button
          type="button"
          class="w-full inline-flex items-center justify-center px-3 py-2 rounded-md bg-blue-500 text-white text-[11px] font-medium hover:bg-blue-600"
          @click="handleLogout"
        >
          로그아웃
        </button>
      </div>
    </aside>

    <!-- Main content -->
    <main class="flex-1 flex flex-col">
      <header class="h-16 px-6 border-b border-slate-200 flex items-center justify-between bg-white/80 backdrop-blur">
        <div>
          <h1 class="text-lg font-semibold">
            {{ currentPage === 'chatbot' ? 'AI 챗봇' : menuItems.find(m => m.id === currentPage)?.label }}
          </h1>
          <p class="text-xs text-slate-500 mt-1">
            SSAFY 학생 생활을 위한 통합 보조 도구
          </p>
        </div>
        <div class="text-right text-xs text-slate-500">
          <div class="font-semibold text-slate-800">
            {{ props.userInfo.name }} ({{ props.userInfo.studentId }})
          </div>
          <div>
            {{ props.userInfo.region }} · {{ props.userInfo.class }}
          </div>
        </div>
      </header>

      <section class="flex-1 overflow-y-auto p-4 md:p-6">
        <component :is="currentComponent()" :user-info="props.userInfo" />
      </section>
    </main>
  </div>
</template>