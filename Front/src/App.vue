<script setup lang="ts">
import { ref, computed } from 'vue'
import Layout from './components/Layout.vue'
import Login from './components/Login.vue'
import Signup from './components/Signup.vue'
import ChatBot from './components/ChatBot.vue'
import MyPage from './components/MyPage.vue'
import Attendance from './components/Attendance.vue'
import Evaluation from './components/Evaluation.vue'
import Algorithm from './components/Algorithm.vue'
import Schedule from './components/Schedule.vue'

type Page =
  | 'chatbot'
  | 'login'
  | 'signup'
  | 'mypage'
  | 'attendance'
  | 'evaluation'
  | 'algorithm'
  | 'schedule'

const currentPage = ref<Page>('login')
const isLoggedIn = ref(false)

const userData = ref({
  studentId: 'S123456',
  name: '홍길동',
  region: '대전',
  class: 'A반',
  attendanceRate: 96,
  title: '성실한 알고리즘 마스터',
  titleRank: 5,
})

const handleLogin = (email: string, password: string) => {
  if (email && password) {
    isLoggedIn.value = true
    currentPage.value = 'chatbot'
  }
}

const handleSignup = (name: string, email: string, password: string) => {
  if (name && email && password) {
    userData.value = {
      ...userData.value,
      name,
    }
    isLoggedIn.value = true
    currentPage.value = 'chatbot'
  }
}

const handleLogout = () => {
  isLoggedIn.value = false
  currentPage.value = 'login'
}

const handleUpdateUserData = (payload: any) => {
  userData.value = {
    ...userData.value,
    ...payload,
  }
}

const renderPage = computed(() => {
  if (!isLoggedIn.value && currentPage.value !== 'login' && currentPage.value !== 'signup') {
    currentPage.value = 'login'
  }

  switch (currentPage.value) {
    case 'login':
      return 'login'
    case 'signup':
      return 'signup'
    case 'chatbot':
      return 'chatbot'
    case 'mypage':
      return 'mypage'
    case 'attendance':
      return 'attendance'
    case 'evaluation':
      return 'evaluation'
    case 'algorithm':
      return 'algorithm'
    case 'schedule':
      return 'schedule'
    default:
      return 'login'
  }
})
</script>

<template>
  <div class="min-h-screen bg-gradient-to-b from-blue-50 to-white">
    <Layout
      v-if="isLoggedIn"
      :current-page="currentPage"
      :user-data="userData"
      :on-navigate="(page: Page) => (currentPage = page)"
      :on-logout="handleLogout"
    >
      <ChatBot v-if="renderPage === 'chatbot'" :user-data="userData" />
      <MyPage
        v-else-if="renderPage === 'mypage'"
        :user-data="userData"
        @update-user-data="handleUpdateUserData"
      />
      <Attendance v-else-if="renderPage === 'attendance'" :user-data="userData" />
      <Evaluation v-else-if="renderPage === 'evaluation'" :user-data="userData" />
      <Algorithm v-else-if="renderPage === 'algorithm'" :user-data="userData" />
      <Schedule v-else-if="renderPage === 'schedule'" :user-data="userData" />
    </Layout>

    <div v-else>
      <Login
        v-if="renderPage === 'login'"
        @login="handleLogin"
        @navigate-to-signup="() => (currentPage = 'signup')"
      />
      <Signup
        v-else
        @signup="handleSignup"
        @navigate-to-login="() => (currentPage = 'login')"
      />
    </div>
  </div>
</template>
