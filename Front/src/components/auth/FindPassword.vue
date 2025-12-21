<!-- // ---------------------------------------------------------
//
// 📌 FindPassword.vue — 비밀번호 찾기 컴포넌트
//
// 기능 요약:
// - 이메일과 이름을 입력받아 비밀번호 재설정 진행 (UI Demo)
// - Signup/Login과 동일한 스타일 적용
//
// --------------------------------------------------------- -->

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { User, Mail } from 'lucide-vue-next'

const router = useRouter()

const formData = ref({
  email: '',
  name: ''
})

const loading = ref(false)

const handleSubmit = async () => {
  if (!formData.value.email || !formData.value.name) {
    alert('모든 필드를 입력해주세요.')
    return
  }

  loading.value = true
  
  try {
    const response = await fetch('http://127.0.0.1:8000/api/auth/find-password/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        email: formData.value.email,
        name: formData.value.name
      })
    })

    const data = await response.json()

    if (response.ok) {
      alert(data.message)
      router.push('/login')
    } else {
      alert(data.error || '비밀번호 찾기에 실패했습니다.')
    }
  } catch (error) {
    console.error(error)
    alert('서버 오류가 발생했습니다.')
  } finally {
    loading.value = false
  }
}

const handleCancel = () => {
  router.back()
}
</script>

<template>
  <div class="min-h-screen bg-[var(--bg-page)] flex items-center justify-center px-4">
    <div class="max-w-md w-full">
      
      <!-- 타이틀 영역 -->
      <div class="text-center mb-8">
        <h1 class="saas-title text-3xl mb-1">Alpha SSAFY</h1>
        <p class="saas-subtitle">비밀번호 찾기</p>
      </div>

      <!-- Form Box -->
      <div class="saas-card">
        
        <div class="text-center mb-6">
          <h2 class="saas-title text-xl text-[var(--text-header)] mb-2">비밀번호 찾기</h2>
          <p class="text-sm text-[var(--text-muted)] break-keep">
            가입시 등록한 이메일을 이용하여 비밀번호를 재설정 해주세요.
          </p>
        </div>
        
        <hr class="border-[var(--border-light)] mb-6" />

        <form @submit.prevent="handleSubmit" class="space-y-4">
          
          <!-- 아이디 (이메일) -->
          <div>
            <label class="block text-sm font-medium text-[var(--text-body)] mb-1">아이디</label>
            <div class="relative">
              <Mail class="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--text-muted)]" size="18"/>
              <input 
                v-model="formData.email" 
                type="email" 
                required 
                placeholder="ID (이메일)"
                class="saas-input pl-10" 
              />
            </div>
          </div>

          <!-- 이름 -->
          <div>
            <label class="block text-sm font-medium text-[var(--text-body)] mb-1">이름</label>
            <div class="relative">
              <User class="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--text-muted)]" size="18"/>
              <input 
                v-model="formData.name" 
                type="text" 
                required 
                placeholder="NAME"
                class="saas-input pl-10" 
              />
            </div>
          </div>

          <!-- 버튼 영역 -->
          <div class="flex gap-3 mt-8">
            <button 
              type="button" 
              @click="handleCancel"
              class="flex-1 py-3 rounded-lg bg-[var(--bg-hover)] text-[var(--text-body)] font-medium hover:bg-gray-200 transition"
            >
              취소
            </button>
            <button 
              type="submit"
              class="flex-1 py-3 rounded-lg btn-primary font-medium transition"
              :disabled="loading"
            >
              {{ loading ? '처리중...' : '비밀번호 찾기' }}
            </button>
          </div>

        </form>
      </div>

    </div>
  </div>
</template>
