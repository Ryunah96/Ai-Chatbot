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
import { useRouter } from 'vue-router'
import { useAuth } from '../../stores/auth'

const router = useRouter()
const { login } = useAuth()

const emit = defineEmits<{
  (e: 'login', email: string, password: string): void
  (e: 'navigate-to-signup'): void
}>()

const email = ref('')
const password = ref('')
const loading = ref(false)
const errorMessage = ref('')

const handleSubmit = async (e: Event) => {
  e.preventDefault()

  if (!email.value || !password.value) return

  loading.value = true
  errorMessage.value = ''

  const result = await login(email.value, password.value)
  loading.value = false

  if (result.success) {
    router.push('/')
  } else {
    errorMessage.value = result.error || 'Login failed'
    alert('로그인 실패: ' + errorMessage.value)
  }
}
</script>

<template>
  <div
    class="min-h-screen bg-[var(--bg-page)] flex items-center justify-center px-4"
  >
    <div class="max-w-md w-full">
      <!-- 타이틀만 남기고 로고 이미지 제거 -->
      <div class="text-center mb-8">
        <h1 class="saas-title text-3xl mb-1">Alpha SSAFY</h1>
        <p class="saas-subtitle">삼성 청년 SW 아카데미</p>
      </div>

      <!-- 로그인 카드(Form) -->
      <div class="saas-card">
        <h2 class="saas-title text-2xl text-center mb-6">로그인</h2>

        <!-- 로그인 입력 폼 -->
        <form class="space-y-4" @submit="handleSubmit">

          <!-- 이메일 입력 -->
          <div>
            <label class="block text-sm font-medium text-[var(--text-body)] mb-1">이메일</label>
            <div class="relative">
              <input
                v-model="email"
                type="email"
                class="saas-input"
                placeholder="name@example.com"
              />
            </div>
          </div>

           <!-- 비밀번호 입력 -->
          <div>
            <label class="block text-sm font-medium text-[var(--text-body)] mb-1">비밀번호</label>
            <div class="relative">
              <input
                v-model="password"
                type="password"
                class="saas-input"
                placeholder="영문, 숫자, 특수문자 조합 8자 이상"
              />
            </div>
          </div>

          <!-- 로그인 버튼 -->
          <button
            type="submit"
            class="w-full py-3 rounded-xl btn-primary text-sm font-medium transition-colors"
          >
            로그인
          </button>
        </form>
        
        <!-- 회원가입 페이지로 이동 -->
        <!-- 회원가입 & 비밀번호 찾기 -->
        <div class="mt-6 flex flex-col gap-2 items-center text-sm text-gray-500">
          <div>
            아직 계정이 없으신가요?
            <button
              type="button"
              class="text-[var(--primary-blue)] font-medium hover:underline ml-1"
              @click="router.push('/signup')"
            >
              회원가입
            </button>
          </div>
          <div>
            <button
              type="button"
              class="text-[var(--text-muted)] hover:text-[var(--text-body)] hover:underline"
              @click="router.push('/find-password')"
            >
              비밀번호 찾기
            </button>
          </div>
        </div>
      </div>

    </div>
  </div>
</template>