<script setup>
import { ref } from 'vue'

const props = defineProps({
  userInfo: {
    type: Object,
    required: true,
  },
})

const records = ref([
  { id: 1, date: '2025-03-10', status: '출석', reason: '' },
  { id: 2, date: '2025-03-11', status: '지각', reason: '지하철 지연' },
  { id: 3, date: '2025-03-12', status: '출석', reason: '' },
])
</script>

<template>
  <div class="max-w-3xl mx-auto bg-white rounded-xl shadow-sm border border-slate-200 p-4">
    <h2 class="text-sm font-semibold mb-3">출결 관리</h2>
    <p class="text-xs text-slate-500 mb-3">
      간단한 데모 데이터만 들어있으며, 실제 프로젝트에서는 이 구조를 확장해 사용할 수 있습니다.
    </p>
    <table class="w-full text-xs">
      <thead>
        <tr class="border-b border-slate-200 text-left">
          <th class="py-2">날짜</th>
          <th class="py-2">상태</th>
          <th class="py-2">사유</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="r in records" :key="r.id" class="border-b border-slate-50">
          <td class="py-2">{{ r.date }}</td>
          <td class="py-2">{{ r.status }}</td>
          <td class="py-2">{{ r.reason || '-' }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>