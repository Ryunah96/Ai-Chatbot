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
import LandingPage from '../components/common/LandingPage.vue'

const router = useRouter()
const route = useRoute()
const { currentUser, isLoggedIn, logout: authLogout, checkAuth } = useAuth()

type Page =
  | 'landing'
  | 'chatbot'
  | 'login'
  | 'signup'
  | 'mypage'
  | 'attendance'
  | 'evaluation'
  | 'algorithm'
  | 'schedule'
  | 'community'

const currentPage = ref<Page>('landing')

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
  currentPage.value = 'landing'
}

const renderPage = computed(() => {
  if (!isLoggedIn.value) {
    // If not logged in, only allow landing, login, or signup
    if (currentPage.value === 'signup') return 'signup'
    if (currentPage.value === 'login') return 'login'
    return 'landing'
  }

  // If logged in
  switch (currentPage.value) {
    case 'landing': return 'landing'
    case 'chatbot': return 'chatbot'
    case 'mypage': return 'mypage'
    case 'attendance': return 'attendance'
    case 'evaluation': return 'evaluation'
    case 'algorithm': return 'algorithm'
    case 'schedule': return 'schedule'
    case 'community': return 'community'
    default: return 'chatbot' // Default to chatbot after login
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
    if (pageFromQuery && ['landing', 'chatbot', 'mypage', 'attendance', 'evaluation', 'algorithm', 'schedule', 'community'].includes(pageFromQuery)) {
      currentPage.value = pageFromQuery
    } else {
      currentPage.value = 'chatbot'
    }
  } else {
    currentPage.value = 'landing'
  }
})

// Watch for login status changes
watch(isLoggedIn, (newVal) => {
  if (newVal) {
    currentPage.value = 'chatbot'
  } else {
    currentPage.value = 'landing'
  }
})

// Watch for route query changes to handle logo clicks or direct URL navigation
watch(() => route.query.page, (newPage) => {
  if (newPage && ['landing', 'chatbot', 'mypage', 'attendance', 'evaluation', 'algorithm', 'schedule', 'community'].includes(newPage as string)) {
    currentPage.value = newPage as Page
  } else if (!isLoggedIn.value) {
    currentPage.value = 'landing'
  }
})
</script>

<template>
  <div class="h-screen flex flex-col bg-gradient-to-b from-blue-50 to-white overflow-hidden">
    <!-- Show LandingPage regardless of login status if it's the requested page -->
    <div v-if="renderPage === 'landing'" class="flex-1 overflow-y-auto pt-20">
      <LandingPage 
          @navigate-login="currentPage = 'login'"
      />
    </div>

    <!-- Handle other pages based on login status -->
    <template v-else>
      <div v-if="!isLoggedIn" class="flex-1 flex flex-col items-center justify-center pt-20 overflow-y-auto">
        <Login
            v-if="renderPage === 'login'"
            @navigate-to-signup="currentPage = 'signup'"
        />
        <Signup
            v-else-if="renderPage === 'signup'"
            @navigate-to-login="currentPage = 'login'"
        />
        <!-- Admin Link -->
        <div v-if="renderPage === 'login'" class="text-center mt-4 pb-4">
            <button @click="goToStudentRegister" class="text-blue-500 underline text-sm">
              Go to Student Registration (Admin)
            </button>
        </div>
      </div>

      <div class="flex-1 flex flex-col pt-20 overflow-hidden">
        <Layout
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
      </div>
    </template>
  </div>
</template>
