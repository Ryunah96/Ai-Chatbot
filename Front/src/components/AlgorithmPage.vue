<script setup>
import { ref } from 'vue'

const props = defineProps({
  userInfo: {
    type: Object,
    required: true,
  },
})

const problems = ref([
  { id: 1, title: '백준 1234번 - 예시 문제', level: '실버 3', status: '풀이완료' },
  { id: 2, title: '프로그래머스 - 해시 문제', level: 'Lv.2', status: '복습필요' },
])
</script>

<template>
  <div class="max-w-3xl mx-auto bg-white rounded-xl shadow-sm border border-slate-200 p-4">
    <h2 class="text-sm font-semibold mb-3">알고리즘 관리</h2>
    <p class="text-xs text-slate-500 mb-3">
      알고리즘 문제 풀이 현황을 간단히 정리한 데모 화면입니다.
    </p>
    <ul class="space-y-2 text-xs">
      <li
        v-for="p in problems"
        :key="p.id"
        class="flex items-center justify-between px-3 py-2 rounded-md border border-slate-200"
      >
        <div>
          <div class="font-medium">{{ p.title }}</div>
          <div class="text-[11px] text-slate-500">{{ p.level }}</div>
        </div>
        <span class="text-[11px] px-2 py-1 rounded-full bg-blue-50 text-blue-600">
          {{ p.status }}
        </span>
      </li>
    </ul>
  </div>
</template>