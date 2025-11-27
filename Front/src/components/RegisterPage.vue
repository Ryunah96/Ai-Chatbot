<script setup>
import { ref } from 'vue'

const emit = defineEmits(['back', 'register'])

const studentId = ref('')
const name = ref('')
const region = ref('')
const className = ref('')
const birthdate = ref('')
const phone = ref('')
const email = ref('')

function handleSubmit(e) {
  e.preventDefault()
  if (!email.value || !name.value || !studentId.value) {
    alert('학번, 이름, 이메일은 필수입니다.')
    return
  }
  emit('register', {
    studentId: studentId.value,
    name: name.value,
    region: region.value,
    class: className.value,
    birthdate: birthdate.value,
    phone: phone.value,
    email: email.value,
  })
}
</script>

<template>
  <div class="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-50 to-blue-100">
    <div class="w-full max-w-lg mx-4 bg-white shadow-xl rounded-xl p-8">
      <div class="mb-6">
        <h1 class="text-2xl font-bold text-gray-900 text-center">회원가입</h1>
        <p class="text-sm text-gray-500 text-center mt-1">
          SSAFY 학생 정보를 입력하고 AI 챗봇 서비스를 시작해보세요.
        </p>
      </div>

      <form class="grid grid-cols-1 md:grid-cols-2 gap-4" @submit="handleSubmit">
        <div class="space-y-1">
          <label class="block text-sm font-medium text-gray-700">학번 *</label>
          <input v-model="studentId" class="w-full px-3 py-2 border rounded-md text-sm" />
        </div>
        <div class="space-y-1">
          <label class="block text-sm font-medium text-gray-700">이름 *</label>
          <input v-model="name" class="w-full px-3 py-2 border rounded-md text-sm" />
        </div>
        <div class="space-y-1">
          <label class="block text-sm font-medium text-gray-700">지역</label>
          <input v-model="region" class="w-full px-3 py-2 border rounded-md text-sm" />
        </div>
        <div class="space-y-1">
          <label class="block text-sm font-medium text-gray-700">반</label>
          <input v-model="className" class="w-full px-3 py-2 border rounded-md text-sm" />
        </div>
        <div class="space-y-1">
          <label class="block text-sm font-medium text-gray-700">생년월일</label>
          <input v-model="birthdate" type="date" class="w-full px-3 py-2 border rounded-md text-sm" />
        </div>
        <div class="space-y-1">
          <label class="block text-sm font-medium text-gray-700">전화번호</label>
          <input v-model="phone" class="w-full px-3 py-2 border rounded-md text-sm" />
        </div>
        <div class="space-y-1 md:col-span-2">
          <label class="block text-sm font-medium text-gray-700">이메일 *</label>
          <input v-model="email" type="email" class="w-full px-3 py-2 border rounded-md text-sm" />
        </div>

        <div class="md:col-span-2 flex flex-col md:flex-row gap-3 mt-4">
          <button
            type="submit"
            class="flex-1 inline-flex items-center justify-center px-4 py-2 rounded-md bg-blue-600 text-white text-sm font-medium hover:bg-blue-700 transition"
          >
            회원가입 완료
          </button>
          <button
            type="button"
            class="flex-1 inline-flex items-center justify-center px-4 py-2 rounded-md border border-gray-300 text-sm font-medium hover:bg-gray-50"
            @click="emit('back')"
          >
            돌아가기
          </button>
        </div>
      </form>
    </div>
  </div>
</template>