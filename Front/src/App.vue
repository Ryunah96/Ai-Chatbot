<script setup lang="ts">
import Navbar from './components/layout/Navbar.vue'
import { useAuth } from './stores/auth'

const { checkAuth } = useAuth()
checkAuth()
</script>

<template>
  <div class="app-container">
    <Navbar />
    <div class="main-content">
      <router-view />
    </div>
  </div>
</template>

<style>
/* 전역 overflow 강제 해제 */
html {
  overflow-y: auto !important;
}

body {
  overflow-y: auto !important;
}

.app-container {
  display: flex;
  flex-direction: column;
  min-height: 100vh; /* height → min-height로 변경 */
  overflow: visible; /* hidden → visible */
}

.main-content {
  margin-top: 80px;
  flex: 1;
  display: flex;
  flex-direction: column;
  /* overflow 완전 제거 */
}
/* Chatbot 페이지에서는 margin-top 제거 */
.main-content:has(.layout-container) {
  margin-top: 0 !important;
}
</style>