<script setup lang="ts">
import { ref } from "vue"

const props = defineProps<{
  userData?: {
    name: string
  }
}>()

const stats = {
  average: 87.3,
  passCount: 8,
  failCount: 0,
  highest: 95,
}

const evaluations = [
  { id: 1, subject: "Java 기초", score: 95, date: "2025-11-25", pass: true },
  { id: 2, subject: "알고리즘", score: 88, date: "2025-11-18", pass: true },
  { id: 3, subject: "데이터베이스", score: 92, date: "2025-11-11", pass: true },
  { id: 4, subject: "Spring Framework", score: 78, date: "2025-11-04", pass: true },
  { id: 5, subject: "JavaScript", score: 85, date: "2025-10-28", pass: true },
  { id: 6, subject: "HTML/CSS", score: 90, date: "2025-10-21", pass: true },
  { id: 7, subject: "Python 기초", score: 82, date: "2025-10-14", pass: true },
  { id: 8, subject: "Git & 협업", score: 88, date: "2025-10-07", pass: true },
]
</script>

<template>
  <div class="max-w-6xl mx-auto pb-16">
    <h2 class="text-2xl font-bold text-gray-800 mb-6">평가 관리</h2>

    <!-- 상단 통계 카드 -->
    <div class="max-w-6xl mx-auto grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">

        <!-- 평균 점수 -->
        <div class="bg-gradient-to-br from-blue-500 to-blue-600 rounded-xl shadow-md p-6 text-white">
          <div class="flex items-center justify-between mb-2">
            <p class="text-sm text-blue-100">평균 점수</p>
            <TrendingUp size="24" />
          </div>
          <p class="text-3xl mb-2">{{ stats.average }}점</p>
          <p class="text-sm text-blue-100">실력 상승중 📈</p>
        </div>

        <!-- 합격 -->
        <div class="bg-gradient-to-br from-green-500 to-green-600 rounded-xl shadow-md p-6 text-white">
          <div class="flex items-center justify-between mb-2">
            <p class="text-sm text-green-100">합격</p>
            <CheckCircle size="24" />
          </div>
          <p class="text-3xl mb-2">{{ stats.passCount }}회</p>
          <p class="text-sm text-green-100">훌륭해요 💯</p>
        </div>

        <!-- 불합격 -->
        <div class="bg-gradient-to-br from-red-500 to-red-600 rounded-xl shadow-md p-6 text-white">
          <div class="flex items-center justify-between mb-2">
            <p class="text-sm text-red-100">불합격</p>
            <XCircle size="24" />
          </div>
          <p class="text-3xl mb-2">{{ stats.failCount }}회</p>
          <p class="text-sm text-red-100">더 파이팅! 💪</p>
        </div>

        <!-- 최고 점수 -->
        <div class="bg-gradient-to-br from-purple-500 to-purple-600 rounded-xl shadow-md p-6 text-white">
          <div class="flex items-center justify-between mb-2">
            <p class="text-sm text-purple-100">최고 점수</p>
            <Code2 size="24" />
          </div>
          <p class="text-3xl mb-2">{{ stats.highest }}점</p>
          <p class="text-sm text-purple-100">대단해요 🏅</p>
        </div>

    </div>


    <!-- 축하 배너 -->
    <div class="bg-gradient-to-r from-yellow-400 to-orange-400 text-white rounded-2xl p-6 shadow-lg mb-8 flex items-center gap-3">
      <span class="text-3xl">🏆</span>
      <div>
        <h3 class="text-xl font-bold">🎉 완벽 합격 달성!</h3>
        <p>모든 평가를 합격하셨습니다. 훌륭해요!</p>
      </div>
    </div>

    <!-- 성적 테이블 -->
    <div class="bg-white rounded-2xl shadow-md overflow-hidden">
      <table class="w-full text-sm">
        <thead class="bg-gray-50 text-gray-700 border-b">
          <tr>
            <th class="px-6 py-4 text-left">과목</th>
            <th class="px-6 py-4 text-left">점수</th>
            <th class="px-6 py-4 text-left">날짜</th>
            <th class="px-6 py-4 text-left">합/불</th>
          </tr>
        </thead>

        <tbody class="divide-y divide-gray-200">
          <tr v-for="ev in evaluations" :key="ev.id" class="hover:bg-gray-50 transition">
            <td class="px-6 py-4 text-gray-800 font-medium">{{ ev.subject }}</td>

            <td class="px-6 py-4">
              <span
                :class="[
                  'font-bold',
                  ev.score >= 90 ? 'text-green-600' :
                  ev.score >= 80 ? 'text-blue-600' :
                  'text-gray-600'
                ]"
              >
                {{ ev.score }}점
              </span>
            </td>

            <td class="px-6 py-4 text-gray-600">{{ ev.date }}</td>

            <td class="px-6 py-4">
              <span
                class="px-3 py-1 rounded-full text-sm font-medium flex items-center gap-2 w-fit"
                :class="ev.pass ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'"
              >
                <span v-if="ev.pass">✔</span>
                <span v-else>❌</span>
                {{ ev.pass ? '합격' : '불합격' }}
              </span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- 차트 영역 -->
    <div class="mt-10 bg-white rounded-2xl shadow-md p-6">
      <h3 class="text-lg font-semibold text-gray-800 mb-4">점수 추이</h3>

      <div class="h-64 border-2 border-dashed rounded-xl text-gray-400 flex items-center justify-center">
        📊 차트 영역 (차트 라이브러리 추가 가능)
      </div>
    </div>
  </div>
</template>
