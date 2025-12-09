<script setup lang="ts">
import { ref } from 'vue'
import logo from '@/assets/alpha_logo1.png'

interface LayoutProps {
  currentPage: string
  onNavigate: (page: string) => void
  userData: any
  onLogout: () => void
}

const props = defineProps<LayoutProps>()

const isMobileMenuOpen = ref(false)

const menuItems = [
  { id: 'chatbot', label: 'AI 챗봇' },
  { id: 'mypage', label: '마이페이지' },
  { id: 'attendance', label: '출결 관리' },
  { id: 'evaluation', label: '평가 관리' },
  { id: 'algorithm', label: '알고리즘' },
  { id: 'schedule', label: '일정 관리' },
  { id: 'community', label: '커뮤니티' },
]

const handleNavigate = (id: string) => {
  props.onNavigate(id)
  isMobileMenuOpen.value = false
}
</script>

<template>
  <div class="min-h-screen bg-gray-50">
    <!-- Header -->
    <header class="bg-[#3396F4] text-white shadow-md sticky top-0 z-50">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex items-center justify-between h-16">
          <!-- Logo -->
          <div
            class="flex items-center gap-3 cursor-pointer"
            @click="handleNavigate('chatbot')"
          >
            <!-- 기존 이모지 박스 제거하고 이미지 삽입 -->
            <div class="w-10 h-10 flex items-center justify-center overflow-hidden">
              <img :src="logo" alt="logo" class="object-contain w-8 h-8" />
            </div>

            <div>
              <p class="font-semibold text-lg leading-tight">AI Chatbot Service</p>
              <p class="text-xs text-blue-100">SSAFY 14기 학습 지원 어시스턴트</p>
            </div>
          </div>

          <!-- Desktop Nav -->
          <nav class="hidden md:flex items-center gap-6">
            <button
              v-for="item in menuItems"
              :key="item.id"
              class="flex items-center gap-2 text-sm font-medium px-3 py-2 rounded-lg transition-colors"
              :class="
                currentPage === item.id
                  ? 'bg-white text-[#3396F4]'
                  : 'text-blue-50 hover:bg-white/10'
              "
              @click="handleNavigate(item.id)"
            >
              <span>{{ item.label }}</span>
            </button>

            <div class="h-6 w-px bg-blue-200/40 mx-2" />

            <div class="flex items-center gap-3">
              <div class="text-right hidden sm:block">
                <p class="text-sm font-medium">{{ props.userData.name }}님</p>
                <p class="text-xs text-blue-100">
                  {{ props.userData.region }} · {{ props.userData.class }} 교육생
                </p>
              </div>
              <button
                class="ml-2 px-4 py-2 rounded-lg text-blue-100 hover:bg-white/10 transition-colors flex items-center gap-2 text-sm"
                @click="props.onLogout()"
              >
                <span>로그아웃</span>
              </button>
            </div>
          </nav>

          <!-- Mobile Menu Button -->
          <button
            class="md:hidden p-2 rounded-lg hover:bg-white/10"
            @click="isMobileMenuOpen = !isMobileMenuOpen"
          >
            <span v-if="!isMobileMenuOpen">☰</span>
            <span v-else>✕</span>
          </button>
        </div>

        <!-- Mobile Menu -->
        <div v-if="isMobileMenuOpen" class="md:hidden pb-4 space-y-2">
          <div class="flex items-center justify-between bg-white/10 rounded-xl px-3 py-2 mb-2">
            <div>
              <p class="text-sm font-medium">{{ props.userData.name }}님</p>
              <p class="text-xs text-blue-100">
                {{ props.userData.region }} · {{ props.userData.class }} 교육생
              </p>
            </div>
            <button
              class="px-3 py-1 rounded-lg text-xs bg-white/10"
              @click="props.onLogout()"
            >
              로그아웃
            </button>
          </div>

          <div class="grid grid-cols-2 gap-2">
            <button
              v-for="item in menuItems"
              :key="item.id"
              class="px-3 py-2 rounded-lg text-sm text-left transition-colors"
              :class="
                currentPage === item.id
                  ? 'bg-white text-[#3396F4]'
                  : 'text-blue-50 hover:bg-white/10'
              "
              @click="handleNavigate(item.id)"
            >
              {{ item.label }}
            </button>
          </div>
        </div>
      </div>
    </header>

    <!-- Content -->
    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
      <slot />
    </main>
  </div>
</template>
