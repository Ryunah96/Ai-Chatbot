<script setup lang="ts">
import { ref, computed } from 'vue'
import { Search, Download, Code2, Trophy, Calendar } from 'lucide-vue-next'

const props = defineProps<{
  userData: any
}>()

const searchQuery = ref('')

const algorithms = [
  {
    id: 1,
    title: '백준 1753 - 최단경로',
    site: '백준',
    language: 'Java',
    difficulty: '골드 4',
    date: '2025-11-28',
    tags: ['다익스트라', '그래프'],
  },
  {
    id: 2,
    title: '프로그래머스 - 네트워크',
    site: '프로그래머스',
    language: 'Python',
    difficulty: 'Level 3',
    date: '2025-11-27',
    tags: ['DFS', 'BFS'],
  },
  {
    id: 3,
    title: '백준 2579 - 계단 오르기',
    site: '백준',
    language: 'C++',
    difficulty: '실버 3',
    date: '2025-11-26',
    tags: ['DP'],
  },
  {
    id: 4,
    title: '백준 11053 - 가장 긴 증가하는 부분 수열',
    site: '백준',
    language: 'Java',
    difficulty: '실버 2',
    date: '2025-11-25',
    tags: ['DP'],
  },
  {
    id: 5,
    title: '프로그래머스 - 타겟 넘버',
    site: '프로그래머스',
    language: 'JavaScript',
    difficulty: 'Level 2',
    date: '2025-11-24',
    tags: ['DFS'],
  },
  {
    id: 6,
    title: '백준 1260 - DFS와 BFS',
    site: '백준',
    language: 'Python',
    difficulty: '실버 2',
    date: '2025-11-23',
    tags: ['DFS', 'BFS', '그래프'],
  },
  {
    id: 7,
    title: '백준 2606 - 바이러스',
    site: '백준',
    language: 'Java',
    difficulty: '실버 3',
    date: '2025-11-22',
    tags: ['DFS', 'BFS'],
  },
  {
    id: 8,
    title: '프로그래머스 - 가장 큰 수',
    site: '프로그래머스',
    language: 'Python',
    difficulty: 'Level 2',
    date: '2025-11-21',
    tags: ['정렬'],
  },
]

const stats = {
  total: 47,
  thisWeek: 12,
  thisMonth: 47,
  bronze: 8,
  silver: 15,
  gold: 10,
  level1: 5,
  level2: 7,
  level3: 2,
}

const getDifficultyColor = (difficulty: string) => {
  if (difficulty.includes('골드')) return 'bg-yellow-100 text-yellow-700'
  if (difficulty.includes('실버')) return 'bg-gray-200 text-gray-700'
  if (difficulty.includes('브론즈')) return 'bg-orange-100 text-orange-700'
  if (difficulty.includes('Level 3')) return 'bg-red-100 text-red-700'
  if (difficulty.includes('Level 2')) return 'bg-blue-100 text-blue-700'
  if (difficulty.includes('Level 1')) return 'bg-green-100 text-green-700'
  return 'bg-gray-100 text-gray-700'
}

const filteredAlgorithms = computed(() =>
  algorithms.filter(
    (algo) =>
      algo.title.toLowerCase().includes(searchQuery.value.toLowerCase()) ||
      algo.tags.some((tag) => tag.toLowerCase().includes(searchQuery.value.toLowerCase()))
  )
)
</script>

<template>
  <div class="max-w-6xl mx-auto">
    <h2 class="text-2xl text-gray-800 mb-6">알고리즘 관리</h2>

    <!-- 통계 -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
      <div class="bg-gradient-to-br from-[#3396F4] to-[#1976D2] rounded-xl shadow-md p-6 text-white">
        <div class="flex items-center justify-between mb-2">
          <p class="text-sm text-blue-100">총 문제 풀이</p>
          <Trophy size="24" />
        </div>
        <p class="text-3xl mb-2">{{ stats.total }}문제</p>
        <p class="text-sm text-blue-100">누적 문제 수</p>
      </div>

      <div class="bg-gradient-to-br from-green-500 to-green-600 rounded-xl shadow-md p-6 text-white">
        <div class="flex items-center justify-between mb-2">
          <p class="text-sm text-green-100">이번 주</p>
          <Calendar size="24" />
        </div>
        <p class="text-3xl mb-2">{{ stats.thisWeek }}문제</p>
        <p class="text-sm text-green-100">꾸준히 풀고 있어요! 🔥</p>
      </div>

      <div class="bg-gradient-to-br from-purple-500 to-purple-600 rounded-xl shadow-md p-6 text-white">
        <div class="flex items-center justify-between mb-2">
          <p class="text-sm text-purple-100">이번 달</p>
          <Code2 size="24" />
        </div>
        <p class="text-3xl mb-2">{{ stats.thisMonth }}문제</p>
        <p class="text-sm text-purple-100">월간 목표 달성! 🎉</p>
      </div>
    </div>

    <!-- 난이도별 -->
    <div class="bg-white rounded-xl shadow-lg p-6 mb-6">
      <h3 class="text-lg text-gray-800 mb-4">난이도별 풀이 현황</h3>
      <div class="grid grid-cols-2 md:grid-cols-6 gap-3">
        <div class="text-center p-3 bg-orange-50 rounded-lg border border-orange-200">
          <p class="text-sm text-orange-600 mb-1">브론즈</p>
          <p class="text-2xl text-orange-700">{{ stats.bronze }}</p>
        </div>
        <div class="text-center p-3 bg-gray-100 rounded-lg border border-gray-300">
          <p class="text-sm text-gray-600 mb-1">실버</p>
          <p class="text-2xl text-gray-700">{{ stats.silver }}</p>
        </div>
        <div class="text-center p-3 bg-yellow-50 rounded-lg border border-yellow-300">
          <p class="text-sm text-yellow-600 mb-1">골드</p>
          <p class="text-2xl text-yellow-700">{{ stats.gold }}</p>
        </div>
        <div class="text-center p-3 bg-green-50 rounded-lg border border-green-200">
          <p class="text-sm text-green-600 mb-1">Level 1</p>
          <p class="text-2xl text-green-700">{{ stats.level1 }}</p>
        </div>
        <div class="text-center p-3 bg-blue-50 rounded-lg border border-blue-200">
          <p class="text-sm text-blue-600 mb-1">Level 2</p>
          <p class="text-2xl text-blue-700">{{ stats.level2 }}</p>
        </div>
        <div class="text-center p-3 bg-red-50 rounded-lg border border-red-200">
          <p class="text-sm text-red-600 mb-1">Level 3</p>
          <p class="text-2xl text-red-700">{{ stats.level3 }}</p>
        </div>
      </div>
    </div>

    <!-- 검색 -->
    <div class="mb-6">
      <div class="relative">
        <Search class="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400" size="20" />
        <input
          v-model="searchQuery"
          type="text"
          placeholder="문제 제목이나 태그로 검색..."
          class="w-full pl-12 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#3396F4] focus:border-transparent outline-none bg-white"
        />
      </div>
    </div>

    <!-- 리스트 -->
    <div class="bg-white rounded-xl shadow-lg overflow-hidden">
      <div class="overflow-x-auto">
        <table class="w-full">
          <thead class="bg-gray-50 border-b border-gray-200">
            <tr>
              <th class="px-6 py-4 text-left text-sm text-gray-600">문제</th>
              <th class="px-6 py-4 text-left text-sm text-gray-600">사이트</th>
              <th class="px-6 py-4 text-left text-sm text-gray-600">언어</th>
              <th class="px-6 py-4 text-left text-sm text-gray-600">난이도</th>
              <th class="px-6 py-4 text-left text-sm text-gray-600">태그</th>
              <th class="px-6 py-4 text-left text-sm text-gray-600">날짜</th>
              <th class="px-6 py-4 text-left text-sm text-gray-600">풀이</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-200">
            <tr
              v-for="algo in filteredAlgorithms"
              :key="algo.id"
              class="hover:bg-gray-50 transition-colors"
            >
              <td class="px-6 py-4">
                <p class="text-gray-800">{{ algo.title }}</p>
              </td>
              <td class="px-6 py-4">
                <span class="px-3 py-1 bg-blue-100 text-blue-700 rounded-full text-sm">
                  {{ algo.site }}
                </span>
              </td>
              <td class="px-6 py-4 text-gray-600">{{ algo.language }}</td>
              <td class="px-6 py-4">
                <span
                  :class="`px-3 py-1 rounded-full text-sm ${getDifficultyColor(algo.difficulty)}`"
                >
                  {{ algo.difficulty }}
                </span>
              </td>
              <td class="px-6 py-4">
                <div class="flex flex-wrap gap-1">
                  <span
                    v-for="tag in algo.tags"
                    class="px-2 py-1 bg-gray-100 text-gray-600 rounded text-xs"
                    >#{{ tag }}</span
                  >
                </div>
              </td>
              <td class="px-6 py-4 text-gray-600 text-sm">{{ algo.date }}</td>
              <td class="px-6 py-4">
                <button class="p-2 hover:bg-gray-100 rounded-lg transition-colors">
                  <Download size="18" class="text-gray-600" />
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
