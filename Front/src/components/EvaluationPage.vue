<script setup>
import { ref } from 'vue'

const props = defineProps({
  userInfo: {
    type: Object,
    required: true,
  },
})

const records = ref([
  { id: 1, type: '중간평가', subject: 'Python', score: 85, maxScore: 100, result: '합격', date: '2025-03-15' },
  { id: 2, type: '모의 테스트', subject: '알고리즘', score: 62, maxScore: 100, result: '보완필요', date: '2025-03-20' },
])
</script>

<template>
  <div class="max-w-3xl mx-auto bg-white rounded-xl shadow-sm border border-slate-200 p-4">
    <h2 class="text-sm font-semibold mb-3">평가 관리</h2>
    <p class="text-xs text-slate-500 mb-3">
      과목별 점수, 합격 여부를 간단히 정리한 데모 화면입니다.
    </p>
    <table class="w-full text-xs">
      <thead>
        <tr class="border-b border-slate-200 text-left">
          <th class="py-2">유형</th>
          <th class="py-2">과목</th>
          <th class="py-2">점수</th>
          <th class="py-2">결과</th>
          <th class="py-2">날짜</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="r in records" :key="r.id" class="border-b border-slate-50">
          <td class="py-2">{{ r.type }}</td>
          <td class="py-2">{{ r.subject }}</td>
          <td class="py-2">{{ r.score }} / {{ r.maxScore }}</td>
          <td class="py-2">{{ r.result }}</td>
          <td class="py-2">{{ r.date }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>