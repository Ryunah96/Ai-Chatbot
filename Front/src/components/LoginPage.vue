<script setup>
import { ref } from 'vue'

const emit = defineEmits(['login', 'show-register'])

const email = ref('')
const password = ref('')

function handleSubmit(e) {
  e.preventDefault()
  if (!email.value) {
    alert('이메일을 입력해주세요.')
    return
  }
  emit('login', email.value)
}
</script>

<template>
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-blue-100">
    <div class="w-full max-w-md mx-4 bg-white shadow-xl rounded-xl p-8">
      <div class="space-y-1 text-center mb-6">
        <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-50 text-blue-600 text-xs font-medium">
          <span class="w-2 h-2 rounded-full bg-blue-500"></span>
          SSAFY 학생 전용 서비스
        </div>
        <h1 class="text-2xl font-bold tracking-tight text-gray-900">
          AI Chatbot for Students
        </h1>
        <p class="text-sm text-gray-500">
          SSAFY 생활을 도와주는 통합 AI 도우미
        </p>
      </div>

      <form class="space-y-4" @submit="handleSubmit">
        <div class="space-y-2 text-left">
          <label class="block text-sm font-medium text-gray-700">이메일</label>
          <input
            v-model="email"
            type="email"
            class="w-full px-3 py-2 border rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="ssafy@example.com"
          />
        </div>

        <div class="space-y-2 text-left">
          <label class="block text-sm font-medium text-gray-700">비밀번호</label>
          <input
            v-model="password"
            type="password"
            class="w-full px-3 py-2 border rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            placeholder="******"
          />
          <p class="text-xs text-gray-400 mt-1">
            데모 버전에서는 비밀번호는 실제로 검증하지 않습니다.
          </p>
        </div>

        <button
          type="submit"
          class="w-full inline-flex items-center justify-center px-4 py-2 rounded-md bg-blue-600 text-white text-sm font-medium hover:bg-blue-700 transition"
        >
          로그인
        </button>
      </form>

      <div class="mt-6 text-center text-sm text-gray-600">
        아직 계정이 없나요?
        <button
          type="button"
          class="text-blue-600 hover:underline font-medium"
          @click="emit('show-register')"
        >
          회원가입하기
        </button>
      </div>
    </div>
  </div>
</template>