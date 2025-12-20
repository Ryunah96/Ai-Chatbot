<script setup lang="ts">
import Navbar from './components/layout/Navbar.vue'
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
.app-container {
  display: flex;
  flex-direction: column;
  height: 100vh;
  overflow: hidden;
}

.main-content {
  margin-top: 80px; /* Navbar 높이만큼 여백 */
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
</style>