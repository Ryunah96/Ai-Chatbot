<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '../stores/auth'
import Layout from '../components/common/Layout.vue'
import ChatBot from '../components/chatbot/ChatBot.vue'

const router = useRouter()
const { currentUser, logout: authLogout } = useAuth()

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
    name: '사용자',
    region: '',
    class: '',
    attendanceRate: 0,
    title: '',
    titleRank: 0,
  }
})

const handleNavigate = (page: string) => {
  if (page === 'chatbot') {
    router.push('/chatbot')
  } else {
    // Other pages are still being handled via HomeView or have their own routes
    // For now, let's assume standard router navigation works if we have routes
    router.push(`/?page=${page}`)
  }
}

const handleLogout = () => {
  authLogout()
  router.push('/')
}
</script>

<template>
  <Layout
    current-page="chatbot"
    :user-data="userData"
    :on-navigate="handleNavigate"
    :on-logout="handleLogout"
  >
    <ChatBot :user-data="userData" />
  </Layout>
</template>
