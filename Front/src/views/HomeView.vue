<script setup lang="ts">
import { onMounted, computed, watch } from 'vue'
import { useAuth } from '../stores/auth'
import Layout from '../components/common/Layout.vue'
import LoginRequired from '../components/common/LoginRequired.vue'

const { isLoggedIn, logout, checkAuth, currentUser } = useAuth()

onMounted(() => {
  checkAuth()
})

const userData = computed(() => ({
  name: currentUser.value?.name || '',
  region: currentUser.value?.region || '',
  class: currentUser.value?.class_no || '',
}))

watch(
  () => isLoggedIn.value,
  (loggedIn) => {
    if (!loggedIn) {
      router.replace('/login')
    }
  }
)

</script>

<template>
  <div class="min-h-screen bg-gradient-to-b from-blue-50 to-white">
    <!-- 로그인 상태 -->
    <Layout
      v-if="isLoggedIn"
      :user-data="userData"
      :on-logout="logout"
    >
      <router-view />
    </Layout>

    <!-- 비로그인 상태 -->
    <LoginRequired v-else />
  </div>
</template>
