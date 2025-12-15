<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuth } from '../stores/auth'
import Layout from '../components/common/Layout.vue'
import Login from '../components/auth/Login.vue'
import Signup from '../components/auth/Signup.vue'
import ChatBot from '../components/chatbot/ChatBot.vue'
import MyPage from '../components/common/MyPage.vue'
import Attendance from '../components/academics/Attendance.vue'
import Evaluation from '../components/academics/Evaluation.vue'
import Algorithm from '../components/academics/Algorithm.vue'
import Schedule from '../components/academics/Schedule.vue'
import Community from '../components/community/Community.vue'

const router = useRouter()
const route = useRoute() // Import useRoute
const { currentUser, isLoggedIn, logout: authLogout, checkAuth } = useAuth()

type Page =
  | 'chatbot'
  | 'login'
  | 'signup'
  | 'mypage'
  | 'attendance'
  | 'evaluation'
  | 'algorithm'
  | 'schedule'
  | 'community'

const currentPage = ref<Page>('login')

const userData = computed(() => {
  if (currentUser.value) {
    return {
      studentId: currentUser.value.student_id || currentUser.value.student_number || '',
      name: currentUser.value.name || '',
      region: currentUser.value.region || '',
      class: currentUser.value.class_no || '',
      attendanceRate: 96,
      title: '성실한 알고리즘 마스터',
      titleRank: 5,
    }
  }
  return {
    studentId: '',
    name: '',
    region: '',
    class: '',
    attendanceRate: 0,
    title: '',
    titleRank: 0,
  }
})

const handleLogout = () => {
  authLogout()
  currentPage.value = 'login'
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
    case 'community':
      return 'community'
    default:
      return 'login'
  }
})

const goToStudentRegister = () => {
  router.push('/register')
}

// Check auth status on mount and initialize currentPage
onMounted(() => {
  checkAuth()
  if (isLoggedIn.value) {
    const pageFromQuery = route.query.page as Page
    if (pageFromQuery && ['chatbot', 'mypage', 'attendance', 'evaluation', 'algorithm', 'schedule', 'community'].includes(pageFromQuery)) {
      currentPage.value = pageFromQuery
    } else {
      currentPage.value = 'chatbot'
    }
  }
})

// Watch for login status changes and update currentPage based on query or default
watch(isLoggedIn, (newVal) => {
  if (newVal) {
    const pageFromQuery = route.query.page as Page
    if (pageFromQuery && ['chatbot', 'mypage', 'attendance', 'evaluation', 'algorithm', 'schedule', 'community'].includes(pageFromQuery)) {
      currentPage.value = pageFromQuery
    } else {
      currentPage.value = 'chatbot'
    }
  } else {
    currentPage.value = 'login'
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
      <Community v-else-if="renderPage === 'community'" :user-data="userData" />
      <MyPage v-else-if="renderPage === 'mypage'" :user-data="userData" />
      <Attendance v-else-if="renderPage === 'attendance'" :user-data="userData" />
      <Evaluation v-else-if="renderPage === 'evaluation'" :user-data="userData" />
      <Algorithm v-else-if="renderPage === 'algorithm'" :user-data="userData" />
      <Schedule v-else-if="renderPage === 'schedule'" :user-data="userData" />
    </Layout>

    <div v-else>
      <Login
        v-if="renderPage === 'login'"
        @navigate-to-signup="() => (currentPage = 'signup')"
      />
      <Signup
        v-else
        @navigate-to-login="() => (currentPage = 'login')"
      />
      <div class="text-center mt-4">
        <button @click="goToStudentRegister" class="text-blue-500 underline">
          Go to Student Registration (Admin)
        </button>
      </div>
    </div>
  </div>
</template>
