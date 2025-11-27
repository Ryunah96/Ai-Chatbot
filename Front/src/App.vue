<script setup>
import { ref } from 'vue'
import LoginPage from './components/LoginPage.vue'
import RegisterPage from './components/RegisterPage.vue'
import MainLayout from './components/MainLayout.vue'

const isAuthenticated = ref(false)
const showRegister = ref(false)
const userInfo = ref(null)

function handleLogin(email) {
  const savedUsers = localStorage.getItem('ssafy_users')
  if (!savedUsers) {
    alert('등록된 사용자가 없습니다. 먼저 회원가입을 해주세요.')
    return
  }
  try {
    const users = JSON.parse(savedUsers)
    const user = users.find(u => u.email === email)
    if (!user) {
      alert('등록되지 않은 이메일입니다.')
      return
    }
    userInfo.value = user
    isAuthenticated.value = true
  } catch (e) {
    console.error(e)
    alert('저장된 사용자 정보를 읽을 수 없습니다.')
  }
}

function handleRegister(newUser) {
  const savedUsers = localStorage.getItem('ssafy_users')
  let users = []
  if (savedUsers) {
    try {
      users = JSON.parse(savedUsers)
    } catch (e) {
      console.error(e)
    }
  }
  users.push(newUser)
  localStorage.setItem('ssafy_users', JSON.stringify(users))
  userInfo.value = newUser
  isAuthenticated.value = true
  showRegister.value = false
}

function handleLogout() {
  isAuthenticated.value = false
  showRegister.value = false
  userInfo.value = null
}
</script>

<template>
  <div class="min-h-screen">
    <RegisterPage
      v-if="!isAuthenticated && showRegister"
      @back="showRegister = false"
      @register="handleRegister"
    />
    <LoginPage
      v-else-if="!isAuthenticated"
      @login="handleLogin"
      @show-register="showRegister = true"
    />
    <MainLayout
      v-else
      :user-info="userInfo"
      @logout="handleLogout"
    />
  </div>
</template>