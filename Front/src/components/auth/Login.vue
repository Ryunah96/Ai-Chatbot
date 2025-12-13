<!-- // ---------------------------------------------------------
//
// 📌 Login.vue — SSAFY 학생 로그인 컴포넌트
//
// 기능 요약:
// - 이메일 + 비밀번호 기반 로그인 처리
// - Pinia Auth Store(login) API 와 연동
// - 로그인 성공 시 메인 페이지('/')로 이동
// - 로그인 실패 시 에러 메시지 출력
// - 회원가입 페이지로 이동 버튼 제공
//
// --------------------------------------------------------- -->

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router' // 라우팅: 로그인 성공 후 홈으로 이동
import { useAuth } from '../../stores/auth' // Pinia 인증 스토어: login() 함수 사용
import logo from '@/assets/logo.png' // 상단 로고 이미지


// Vue Router 인스턴스
const router = useRouter()

// Pinia Auth Store에서 login 함수 가져오기
const { login } = useAuth()

// 부모 컴포넌트로 전달 가능한 이벤트 정의
// - login: 로그인 요청 이벤트
// - navigate-to-signup: 회원가입 페이지 이동 요청
const emit = defineEmits<{
  (e: 'login', email: string, password: string): void
  (e: 'navigate-to-signup'): void
}>()


// 상태 변수 (양방향 입력 + UI 상태)
const email = ref('') // 사용자 입력 이메일
const password = ref('') // 사용자 입력 비밀번호
const loading = ref(false) // 로그인 요청 중 로딩 상태
const errorMessage = ref('') // 실패 시 표시할 에러 메시지

// 로그인 처리 함수 — 로그인 폼 제출 시 호출되는 핵심 로직
const handleSubmit = async (e: Event) => {
  e.preventDefault() // 기본 form submit 동작 방지

  // 이메일/비밀번호가 비어있을 경우 요청하지 않음
  if (!email.value || !password.value) return

  loading.value = true // 로딩 시작
  errorMessage.value = '' // 이전 오류 초기화

  // Pinia Auth Store의 login(email, password) 요청
  const result = await login(email.value, password.value)
  loading.value = false // 로딩 종료

  // 로그인 성공 → 홈('/')으로 이동
  if (result.success) {
    router.push('/') // 홈 화면으로 이동 (챗봇 표시 페이지)
    
  } 
    // 로그인 실패 → 에러 메시지 표시
    else {
    errorMessage.value = result.error || 'Login failed'
    alert('로그인 실패: ' + errorMessage.value)
  }
}
</script>

<!-- -------------------------------------------------------
📌 Template — 로그인 UI 영역
- 상단 로고 및 타이틀
- 이메일/비밀번호 입력 폼
- 로그인 버튼
- 회원가입 이동 버튼
-------------------------------------------------------- -->
<template>
  <div
    class="min-h-screen bg-gradient-to-br from-[#3396F4] to-[#1976D2] flex items-center justify-center px-4"
  >
    <div class="max-w-md w-full">
      <!-- Logo & Title -->
      <div class="text-center mb-8">
        <div
          class="inline-flex items-center justify-center w-20 h-20 mb-4 overflow-hidden"
        >
          <img :src="logo" alt="logo" class="w-20 h-20 object-contain" />
        </div>
        <h1 class="text-white text-3xl mb-2">Alpha SSAFY</h1>
        <p class="text-blue-100">삼성 청년 SW 아카데미</p>
      </div>

      <!-- 로그인 카드(Form) -->
      <div class="bg-white rounded-2xl shadow-2xl p-8">
        <h2 class="text-2xl text-center text-gray-800 mb-6">로그인</h2>

        <!-- 로그인 입력 폼 -->
        <form class="space-y-4" @submit="handleSubmit">

          <!-- 이메일 입력 -->
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">이메일</label>
            <div class="relative">
              <input
                v-model="email"
                type="email"
                class="w-full px-4 py-3 rounded-xl border border-gray-200 text-sm focus:outline-none focus:ring-2 focus:ring-[#3396F4] focus:border-transparent"
                placeholder="name@example.com"
              />
            </div>
          </div>

           <!-- 비밀번호 입력 -->
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">비밀번호</label>
            <div class="relative">
              <input
                v-model="password"
                type="password"
                class="w-full px-4 py-3 rounded-xl border border-gray-200 text-sm focus:outline-none focus:ring-2 focus:ring-[#3396F4] focus:border-transparent"
                placeholder="영문, 숫자, 특수문자 조합 8자 이상"
              />
            </div>
          </div>

          <!-- 로그인 버튼 -->
          <button
            type="submit"
            class="w-full py-3 rounded-xl bg-[#3396F4] text-white text-sm font-medium hover:bg-[#1976D2] transition-colors"
          >
            로그인
          </button>
        </form>
        
        <!-- 회원가입 페이지로 이동 -->
        <div class="mt-4 text-center text-sm text-gray-500">
          아직 계정이 없으신가요?
          <button
            type="button"
            class="text-[#3396F4] font-medium hover:underline"
            @click="router.push('/signup')"
          >
            회원가입
          </button>
        </div>
      </div>


    </div>
  </div>
</template>
