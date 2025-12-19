<!-- // ---------------------------------------------------------
//
// 📌 MainLayout.vue — SSAFY AI 챗봇 메인 레이아웃 컴포넌트
//
// 기능 요약:
// - 상단 고정(Header) + 좌/우 콘텐츠 영역 레이아웃 제공
// - 상단 네비게이션 메뉴(챗봇, 마이페이지, 출결, 평가, 알고리즘, 일정, 커뮤니티)
// - 현재 URL(route.path)에 따라 선택된 메뉴 하이라이트
// - 유저 정보(이름, 지역, 반) 표시 및 로그아웃 버튼 제공
// - 모바일 환경에서 햄버거 버튼 + 접이식 메뉴 지원
// - <slot> 으로 내부 페이지(자식 라우트 컴포넌트) 콘텐츠 주입
//
// --------------------------------------------------------- -->

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import logo from '@/assets/alpha_logo1.png'

// 🔹 Props 정의 (라우터 전환 후 필요한 것만 유지)
interface LayoutProps {
  userData: any        // 로그인한 유저 정보
  onLogout: () => void // 로그아웃 콜백 (auth 상태 초기화)
}

// 부모(HomeView)로부터 props 주입
const props = defineProps<LayoutProps>()

// vue-router
const router = useRouter()
const route = useRoute()

// 모바일 메뉴(햄버거 메뉴) 오픈 여부 상태
const isMobileMenuOpen = ref(false)

// 상단/모바일 공통으로 사용할 메뉴 목록 정의
// 👉 path는 router 기준
const menuItems = [
  { path: '/chatbot', label: 'AI 챗봇' },
  { path: '/mypage', label: '마이페이지' },
  { path: '/attendance', label: '출결 관리' },
  { path: '/evaluation', label: '평가 관리' },
  { path: '/algorithm', label: '알고리즘' },
  { path: '/schedule', label: '일정 관리' },
  { path: '/community', label: '커뮤니티' },
]

// 현재 활성화된 메뉴인지 판단
const isActive = (path: string) => {
  return route.path.startsWith(path)
}

// 네비게이션 버튼 클릭 시 라우터 이동
const navigateTo = (path: string) => {
  router.push(path)
  isMobileMenuOpen.value = false
}

// ✅ 로그아웃 처리
// - auth 상태 초기화
// - 로그인 페이지로 이동
const handleLogout = () => {
  props.onLogout()
  router.replace('/login') // 뒤로가기로 다시 들어오지 못하게 replace 사용
}
</script>

<!-- -------------------------------------------------------
📌 Template — 메인 레이아웃 구조
-------------------------------------------------------- -->
<template>
  <div class="min-h-screen bg-gray-50">
    <!-- Header -->
    <header class="bg-[#3396F4] text-white shadow-md sticky top-0 z-50">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <!-- 상단 한 줄 -->
        <div class="flex items-center justify-between h-16">
          <!-- Logo -->
          <div
            class="flex items-center gap-3 cursor-pointer"
            @click="navigateTo('/chatbot')"
          >
            <div class="w-10 h-10 flex items-center justify-center overflow-hidden">
              <img :src="logo" alt="logo" class="object-contain w-8 h-8" />
            </div>
            <div>
              <p class="font-semibold text-lg leading-tight">AI Chatbot Service</p>
              <p class="text-xs text-blue-100">SSAFY 14기 학습 지원 어시스턴트</p>
            </div>
          </div>

          <!-- 💻 Desktop Navigation -->
          <nav class="hidden md:flex items-center gap-6">
            <button
              v-for="item in menuItems"
              :key="item.path"
              class="flex items-center gap-2 text-sm font-medium px-3 py-2 rounded-lg transition-colors"
              :class="
                isActive(item.path)
                  ? 'bg-white text-[#3396F4]'
                  : 'text-blue-50 hover:bg-white/10'
              "
              @click="navigateTo(item.path)"
            >
              {{ item.label }}
            </button>

            <div class="h-6 w-px bg-blue-200/40 mx-2" />

            <!-- 유저 정보 + 로그아웃 -->
            <div class="flex items-center gap-3">
              <div class="text-right hidden sm:block">
                <p class="text-sm font-medium">{{ props.userData.name }}님</p>
                <p class="text-xs text-blue-100">
                  {{ props.userData.region }} · {{ props.userData.class }} 교육생
                </p>
              </div>
              <button
                class="ml-2 px-4 py-2 rounded-lg text-blue-100 hover:bg-white/10 transition-colors text-sm"
                @click="handleLogout"
              >
                로그아웃
              </button>
            </div>
          </nav>

          <!-- 📱 Mobile Menu Button -->
          <button
            class="md:hidden p-2 rounded-lg hover:bg-white/10"
            @click="isMobileMenuOpen = !isMobileMenuOpen"
          >
            <span v-if="!isMobileMenuOpen">☰</span>
            <span v-else>✕</span>
          </button>
        </div>

        <!-- 📱 Mobile Menu -->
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
              @click="handleLogout"
            >
              로그아웃
            </button>
          </div>

          <div class="grid grid-cols-2 gap-2">
            <button
              v-for="item in menuItems"
              :key="item.path"
              class="px-3 py-2 rounded-lg text-sm text-left transition-colors"
              :class="
                isActive(item.path)
                  ? 'bg-white text-[#3396F4]'
                  : 'text-blue-50 hover:bg-white/10'
              "
              @click="navigateTo(item.path)"
            >
              {{ item.label }}
            </button>
          </div>
        </div>
      </div>
    </header>

    <!-- 🧩 Content 영역 -->
    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
      <slot />
    </main>
  </div>
</template>
