<script setup>
import { ref } from 'vue'

const props = defineProps({
  userInfo: {
    type: Object,
    required: true,
  },
})

const schedules = ref([
  { id: 1, title: '팀 프로젝트 회의', date: '2025-03-18', type: '프로젝트' },
  { id: 2, title: '코딩 테스트 대비 스터디', date: '2025-03-19', type: '알고리즘' },
  { id: 3, title: 'Python 시험', date: '2025-03-25', type: '평가' },
])
</script>

<template>
  <div class="max-w-3xl mx-auto bg-white rounded-xl shadow-sm border border-slate-200 p-4">
    <h2 class="text-sm font-semibold mb-3">일정 관리</h2>
    <p class="text-xs text-slate-500 mb-3">
      SSAFY 생활과 관련된 주요 일정을 한눈에 볼 수 있는 데모 화면입니다.
    </p>
    <ul class="space-y-2 text-xs">
      <li
        v-for="s in schedules"
        :key="s.id"
        class="flex items-center justify-between px-3 py-2 rounded-md border border-slate-200"
      >
        <div>
          <div class="font-medium">{{ s.title }}</div>
          <div class="text-[11px] text-slate-500">{{ s.type }}</div>
        </div>
        <span class="text-[11px] text-slate-600">{{ s.date }}</span>
      </li>
    </ul>
  </div>
</template>