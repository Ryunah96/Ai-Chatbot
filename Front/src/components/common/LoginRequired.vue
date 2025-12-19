<script setup lang="ts">
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '@/stores/auth'

const router = useRouter()
const { isLoggedIn } = useAuth()

const goToLogin = () => {
  router.replace('/login')
}

// 🔐 핵심: 페이지가 복원되더라도 무조건 인증 상태 검사
onMounted(() => {
  if (isLoggedIn.value) {
    router.replace('/chatbot')
  }
})
</script>

<template>
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-b from-blue-50 to-white">
    <!-- 🔔 안내 카드 -->
    <div
      class="
        bg-white
        rounded-2xl
        shadow-lg
        border border-gray-200
        px-8 py-8
        w-full max-w-md
        text-center
      "
    >
      <h2 class="text-xl font-bold text-gray-800 mb-2">
        로그인이 필요합니다
      </h2>

      <p class="text-sm text-gray-500 mb-6">
        서비스를 이용하려면 로그인해 주세요.
      </p>

      <button
        @click="goToLogin"
        class="
          block
          w-60
          px-6 py-3
          bg-[#3396F4]
          text-white
          rounded-xl
          hover:bg-[#1976D2]
          transition-all
          font-medium
          shadow-md
          mx-auto
        "
      >
        로그인 하러 가기
      </button>
    </div>
  </div>
</template>
