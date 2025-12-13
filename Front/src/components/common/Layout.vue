<!-- // ---------------------------------------------------------
//
// 📌 MainLayout.vue — SSAFY AI 챗봇 메인 레이아웃 컴포넌트
//
// 기능 요약:
// - 상단 고정(Header) + 좌/우 콘텐츠 영역 레이아웃 제공
// - 상단 네비게이션 메뉴(챗봇, 마이페이지, 출결, 평가, 알고리즘, 일정, 커뮤니티)
// - 현재 페이지(currentPage)에 따라 선택된 메뉴 하이라이트
// - 유저 정보(이름, 지역, 반) 표시 및 로그아웃 버튼 제공
// - 모바일 환경에서 햄버거 버튼 + 접이식 메뉴 지원
// - <slot> 으로 내부 페이지(자식 컴포넌트) 콘텐츠를 주입받는 레이아웃 역할
//
// --------------------------------------------------------- -->

<script setup lang="ts">
import { ref } from 'vue'
import logo from '@/assets/alpha_logo1.png' // 상단 좌측 로고 이미지

interface LayoutProps {
  currentPage: string // 현재 활성화된 페이지 ID (예: 'chatbot', 'attendance' 등)
  onNavigate: (page: string) => void // 상단 메뉴 클릭 시 호출할 네비게이션 콜백 (부모로 전달)
  userData: any // 로그인한 유저 정보 (name, region, class 등)
  onLogout: () => void //로그아웃 버튼 클릭 시 실행할 콜백
}

// 부모 컴포넌트로부터 Props 주입
const props = defineProps<LayoutProps>()

// 모바일 메뉴(햄버거 메뉴) 오픈 여부 상태
const isMobileMenuOpen = ref(false)

// 상단/모바일 공통으로 사용할 메뉴 목록 정의
const menuItems = [
  { id: 'chatbot', label: 'AI 챗봇' },
  { id: 'mypage', label: '마이페이지' },
  { id: 'attendance', label: '출결 관리' },
  { id: 'evaluation', label: '평가 관리' },
  { id: 'algorithm', label: '알고리즘' },
  { id: 'schedule', label: '일정 관리' },
  { id: 'community', label: '커뮤니티' },
]


// 네비게이션 버튼 클릭 시 호출되는 함수
// - props.onNavigate(id) 를 통해 부모에게 페이지 변경 요청
// - 모바일에서는 클릭 후 메뉴를 자동으로 닫도록 isMobileMenuOpen = false
const handleNavigate = (id: string) => {
  props.onNavigate(id)
  isMobileMenuOpen.value = false
}
</script>

<!-- -------------------------------------------------------
📌 Template — 메인 레이아웃 구조
- 상단 고정 헤더(Header)
- PC / 모바일 각각 다른 네비게이션 UI
- 유저 정보 및 로그아웃 UI
- <slot> 으로 실제 페이지 콘텐츠 주입
-------------------------------------------------------- -->
<template>
  <div class="min-h-screen bg-gray-50">
    <!-- Header -->
    <header class="bg-[#3396F4] text-white shadow-md sticky top-0 z-50">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <!-- 상단 한 줄: 로고 + 데스크탑 네비게이션 + 모바일 메뉴 버튼 -->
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

            <!-- 서비스 이름 / 서브텍스트 -->
            <div>
              <p class="font-semibold text-lg leading-tight">AI Chatbot Service</p>
              <p class="text-xs text-blue-100">SSAFY 14기 학습 지원 어시스턴트</p>
            </div>
          </div>

          <!-- 💻 Desktop Navigation (md 이상에서만 보임) -->
          <nav class="hidden md:flex items-center gap-6">
            <!-- 상단 메뉴 버튼들 -->
            <button
              v-for="item in menuItems"
              :key="item.id"
              class="flex items-center gap-2 text-sm font-medium px-3 py-2 rounded-lg transition-colors"
              :class="
                currentPage === item.id
                  ? 'bg-white text-[#3396F4]' // 현재 선택된 메뉴 스타일
                  : 'text-blue-50 hover:bg-white/10' // 일반 메뉴 hover 효과
              "
              @click="handleNavigate(item.id)"
            >
              <span>{{ item.label }}</span>
            </button>

            <!-- 메뉴와 유저 영역 사이 구분선 -->
            <div class="h-6 w-px bg-blue-200/40 mx-2" />

            <!-- 우측 유저 정보 + 로그아웃 -->
            <div class="flex items-center gap-3">
              <!-- 유저 이름/지역/반 정보 (sm 이상에서 표시) -->
              <div class="text-right hidden sm:block">
                <p class="text-sm font-medium">{{ props.userData.name }}님</p>
                <p class="text-xs text-blue-100">
                  {{ props.userData.region }} · {{ props.userData.class }} 교육생
                </p>
              </div>
              <!-- 로그아웃 버튼 -->
              <button
                class="ml-2 px-4 py-2 rounded-lg text-blue-100 hover:bg-white/10 transition-colors flex items-center gap-2 text-sm"
                @click="props.onLogout()"
              >
                <span>로그아웃</span>
              </button>
            </div>
          </nav>

          <!-- 📱 Mobile Menu Button (md 미만에서만 보임) -->
          <button
            class="md:hidden p-2 rounded-lg hover:bg-white/10"
            @click="isMobileMenuOpen = !isMobileMenuOpen"
          >
            <!-- 햄버거 / 닫기 아이콘 텍스트 -->
            <span v-if="!isMobileMenuOpen">☰</span>
            <span v-else>✕</span>
          </button>
        </div>

        <!-- 📱 Mobile Menu (토글 방식) -->
        <div v-if="isMobileMenuOpen" class="md:hidden pb-4 space-y-2">
          <!-- 상단: 유저 정보 + 로그아웃 버튼 (모바일 버전) -->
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

          <!-- 메뉴 목록 (두 열로 배치) -->
          <div class="grid grid-cols-2 gap-2">
            <button
              v-for="item in menuItems"
              :key="item.id"
              class="px-3 py-2 rounded-lg text-sm text-left transition-colors"
              :class="
                currentPage === item.id
                  ? 'bg-white text-[#3396F4]' // 현재 페이지인 경우
                  : 'text-blue-50 hover:bg-white/10' // 일반 버튼
              "
              @click="handleNavigate(item.id)"
            >
              {{ item.label }}
            </button>
          </div>
        </div>
      </div>
    </header>

    <!-- 🧩 Content 영역 — 실제 페이지 내용은 slot으로 주입 -->
    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
      <slot />
    </main>
  </div>
</template>
