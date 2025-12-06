<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '../../stores/auth'
import logo from '@/assets/logo.png'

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
    router.push('/') // Redirect to home which will show chatbot when logged in
  } else {
    errorMessage.value = result.error || 'Login failed'
    alert('로그인 실패: ' + errorMessage.value)
  }
}
</script>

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

      <!-- Login Form -->
      <div class="bg-white rounded-2xl shadow-2xl p-8">
        <h2 class="text-2xl text-center text-gray-800 mb-6">로그인</h2>

        <form class="space-y-4" @submit="handleSubmit">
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

          <button
            type="submit"
            class="w-full py-3 rounded-xl bg-[#3396F4] text-white text-sm font-medium hover:bg-[#1976D2] transition-colors"
          >
            로그인
          </button>
        </form>

        <div class="mt-4 text-center text-sm text-gray-500">
          아직 계정이 없으신가요?
          <button
            type="button"
            class="text-[#3396F4] font-medium hover:underline"
            @click="emit('navigate-to-signup')"
          >
            회원가입
          </button>
        </div>
      </div>

      <!-- Info -->
      <div class="mt-6 text-center text-blue-100 text-sm">
        <p>💡 Demo: 아무 이메일/비밀번호로 로그인 가능</p>
      </div>
    </div>
  </div>
</template>
