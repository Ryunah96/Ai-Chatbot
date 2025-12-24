<script setup lang="ts">
import { ref, computed, onMounted, watch, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '../../stores/auth'
import api from '../../api'
import { Search, Code2, Trophy, Calendar, Plus, X, Edit, Trash2, Upload, FileText, Flame, CheckCircle2, ChevronLeft, ChevronRight, ChevronsLeft, ChevronsRight } from 'lucide-vue-next'

const props = defineProps<{
  userData: any
}>()

const router = useRouter()
const { currentUser, setCodeForViewing } = useAuth()
const searchQuery = ref('')

// 타입 지정
interface Algorithm {
  algo_id: number
  problem_title: string
  platform: string
  language: string
  difficulty: string
  code: string
  uploaded_at: string
}
const algorithms = ref<Algorithm[]>([])

const loading = ref(false)
const showModal = ref(false)
const isEditMode = ref(false)
const isOpeningEdit = ref(false)
const editingId = ref(null)
const newAlgorithm = ref({
  problem_title: '',
  platform: '백준',
  language: 'Python',
  difficulty: '실버',
  code: ''
})

// 백준, SWEA 플랫폼별 난이도 설정을 위함
const bojTier = ref('')
const bojLevel = ref('')
const bojTiers = ['브론즈', '실버', '골드', '플래티넘', '다이아']
const bojLevels = [1, 2, 3, 4, 5]
const sweaDifficulties = ['D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7', 'D8']

const difficultyColorMap: Record<string, string> = {
  // ======================
  // 백준 (글씨 색만)
  // ======================
  '브론즈': 'text-amber-700 font-semibold',
  '실버': 'text-gray-500 font-semibold',
  '골드': 'text-yellow-600 font-semibold',
  '플래티넘': 'text-sky-600 font-semibold',
  '다이아': 'text-indigo-600 font-semibold',

  // ======================
  // SWEA (형광펜 박스)
  // ======================
  'D1': 'bg-yellow-100 text-yellow-800 px-2 py-1 rounded',
  'D2': 'bg-yellow-100 text-yellow-800 px-2 py-1 rounded',

  'D3': 'bg-green-100 text-green-800 px-2 py-1 rounded',
  'D4': 'bg-green-100 text-green-800 px-2 py-1 rounded',

  'D5': 'bg-sky-100 text-sky-800 px-2 py-1 rounded',
  'D6': 'bg-blue-100 text-blue-800 px-2 py-1 rounded',

  'D7': 'bg-red-100 text-red-700 px-2 py-1 rounded',
  'D8': 'bg-red-200 text-red-800 px-2 py-1 rounded',
}

const getDifficultyBadgeClass = (difficulty: string) => {
  if (!difficulty) return 'bg-gray-100 text-gray-700'

  // 백준: "실버 3" → tier = "실버"
  const [maybeTier] = difficulty.split(' ')
  if (difficultyColorMap[maybeTier]) return difficultyColorMap[maybeTier]

  // SWEA: "D3"
  if (difficultyColorMap[difficulty]) return difficultyColorMap[difficulty]

  return 'bg-gray-100 text-gray-700'
}




const isBOJ = computed(() => newAlgorithm.value.platform === '백준')
const isSWEA = computed(() => newAlgorithm.value.platform === 'SWEA')


const fileName = ref('')

const codeContentRef = ref<HTMLDivElement | null>(null);

const handleWheel = (event: WheelEvent) => {
  if (codeContentRef.value) {
    event.preventDefault(); // Prevent default scroll behavior
    codeContentRef.value.scrollTop += event.deltaY;
  }
};

const loadAlgorithms = async () => {
  if (!currentUser.value?.student_id) return
  
  loading.value = true
  try {
    const response = await api.get(`/students/${currentUser.value.student_id}/algorithms/`)
    algorithms.value = response.data
  } catch (error) {
    console.error('Failed to load algorithms:', error)
  } finally {
    loading.value = false
  }
}

const openEditModal = async (algo: any) => {
  isOpeningEdit.value = true
  isEditMode.value = true
  editingId.value = algo.algo_id

  if (algo.platform !== '백준' && algo.platform !== 'SWEA') {
    newAlgorithm.value.platform = 'custom'
    customPlatform.value = algo.platform
  } else {
    newAlgorithm.value.platform = algo.platform
    customPlatform.value = ''
  }

  newAlgorithm.value.problem_title = algo.problem_title
  newAlgorithm.value.language = algo.language
  newAlgorithm.value.difficulty = algo.difficulty

  if (algo.platform === '백준' && algo.difficulty) {
    const [tier, level] = algo.difficulty.split(' ')
    bojTier.value = tier || ''
    bojLevel.value = level ? Number(level) : ''
  } else {
    bojTier.value = ''
    bojLevel.value = ''
  }

  newAlgorithm.value.code = algo.code
  fileName.value = '기존 코드 유지됨 (새 파일 업로드 시 덮어쓰기)'
  showModal.value = true

  await nextTick()
  isOpeningEdit.value = false
}





const openCreateModal = () => {
  isEditMode.value = false
  editingId.value = null
  newAlgorithm.value = {
    problem_title: '',
    platform: '',
    language: 'Python',
    difficulty: '',
    code: ''
  }
  customPlatform.value = ''
  fileName.value = ''
  showModal.value = true
}



const openCodePage = (algo: any) => {
  if (!algo.code) return
  setCodeForViewing(algo.code, algo.problem_title)
  router.push('/code')
}

const handleFileUpload = (event: Event) => {
  const target = event.target as HTMLInputElement
  if (target.files && target.files.length > 0) {
    const file = target.files[0]
    fileName.value = file.name
    
    const reader = new FileReader()
    reader.onload = (e) => {
      if (e.target?.result) {
        newAlgorithm.value.code = e.target.result as string
      }
    }
    reader.readAsText(file)
  }
}

const addAlgorithm = async () => {
  if (!currentUser.value?.student_id) return

  if (!newAlgorithm.value.code) {
    alert('코드 파일을 업로드해주세요.')
    return
  }

  const platformToSave =
    newAlgorithm.value.platform === 'custom'
      ? customPlatform.value
      : newAlgorithm.value.platform

  try {
    if (isEditMode.value && editingId.value) {
      await api.put(`/algorithms/${editingId.value}/`, {
        problem_title: newAlgorithm.value.problem_title,
        platform: platformToSave,
        language: newAlgorithm.value.language,
        difficulty: newAlgorithm.value.difficulty,
        code: newAlgorithm.value.code,
        student: currentUser.value.student_id
      })

      alert('알고리즘 문제가 수정되었습니다!')
    } else {
      await api.post(`/students/${currentUser.value.student_id}/algorithms/`, {
        problem_title: newAlgorithm.value.problem_title,
        platform: platformToSave,
        language: newAlgorithm.value.language,
        difficulty: newAlgorithm.value.difficulty,
        code: newAlgorithm.value.code,
        uploaded_at: new Date().toISOString()
      })

      alert('알고리즘 문제가 추가되었습니다!')
    }
    
    showModal.value = false
    newAlgorithm.value = {
      problem_title: '',
      platform: '백준',
      language: 'Python',
      difficulty: '실버',
      code: ''
    }
    fileName.value = ''
    await loadAlgorithms()
  } catch (error) {
    console.error('Failed to save algorithm:', error)
    alert('알고리즘 저장 실패')
  }
}

const deleteAlgorithm = async (id: number) => {
  if (!confirm('정말 삭제하시겠습니까?')) return
  
  try {
    await api.delete(`/algorithms/${id}/`)
    alert('알고리즘 문제가 삭제되었습니다!')
    await loadAlgorithms()
  } catch (error) {
    console.error('Failed to delete algorithm:', error)
    alert('삭제 실패')
  }
}

// 페이지네이션 상태
const currentPage = ref(1)
const itemsPerPage = 10

// 검색 결과 필터링 및 최신순 정렬
const filteredAlgorithms = computed(() => {
  const filtered = algorithms.value.filter((algo: any) =>
    algo.problem_title.toLowerCase().includes(searchQuery.value.toLowerCase()) ||
    algo.platform.toLowerCase().includes(searchQuery.value.toLowerCase())
  )
  
  // 날짜 내림차순(최신순) 정렬 추가
  return filtered.sort((a, b) => new Date(b.uploaded_at).getTime() - new Date(a).getTime())
})

// 페이지네이션 적용된 알고리즘 목록
const paginatedAlgorithms = computed(() => {
  const start = (currentPage.value - 1) * itemsPerPage
  const end = start + itemsPerPage
  return filteredAlgorithms.value.slice(start, end)
})

// 전체 페이지 수
const totalPages = computed(() => {
  return Math.ceil(filteredAlgorithms.value.length / itemsPerPage) || 1
})

// 표시할 페이지 번호 목록 (최대 5개)
const visiblePages = computed(() => {
  const maxVisible = 5
  const total = totalPages.value
  const current = currentPage.value
  
  if (total <= maxVisible) {
    return Array.from({ length: total }, (_, i) => i + 1)
  }
  
  let start = Math.max(1, current - Math.floor(maxVisible / 2))
  let end = start + maxVisible - 1
  
  if (end > total) {
    end = total
    start = Math.max(1, end - maxVisible + 1)
  }
  
  return Array.from({ length: end - start + 1 }, (_, i) => start + i)
})

// 검색어 변경 시 페이지 초기화
watch(searchQuery, () => {
  currentPage.value = 1
})

const platformCountMap = computed(() => {
  const map: Record<string, number> = {}

  algorithms.value.forEach(a => {
    map[a.platform] = (map[a.platform] || 0) + 1
  })

  return map
})


const difficultyStats = computed(() => {
  const map: Record<string, number> = {}

  algorithms.value.forEach(a => {
    if (!a.difficulty) return
    map[a.difficulty] = (map[a.difficulty] || 0) + 1
  })

  return Object.fromEntries(
    Object.entries(map).sort(([a], [b]) => a.localeCompare(b))
  )
})



const currentStreak = computed(() => {
  if (algorithms.value.length === 0) return 0

  const solvedDates = [...new Set(
    algorithms.value.map((a: any) => new Date(a.uploaded_at).toLocaleDateString('sv-SE'))
  )].sort((a, b) => new Date(b).getTime() - new Date(a).getTime())

  const todayStr = new Date().toLocaleDateString('sv-SE')
  const yesterday = new Date()
  yesterday.setDate(yesterday.getDate() - 1)
  const yesterdayStr = yesterday.toLocaleDateString('sv-SE')

  // 가장 최근 풀이 날짜가 오늘이나 어제가 아니면 스트릭은 끊긴 것으로 간주 (0)
  if (solvedDates[0] !== todayStr && solvedDates[0] !== yesterdayStr) {
    return 0
  }

  let streak = 1
  let currentDate = new Date(solvedDates[0])

  for (let i = 1; i < solvedDates.length; i++) {
    const prevDate = new Date(solvedDates[i])
    const diffDays = Math.round(
      (currentDate.getTime() - prevDate.getTime()) / (1000 * 60 * 60 * 24)
    )

    if (diffDays === 1) {
      streak++
      currentDate = prevDate
    } else {
      break
    }
  }

  return streak
})

const today = computed(() => new Date().toLocaleDateString('sv-SE'))

const streakMessage = computed(() => {
  const day = Number(currentStreak.value)

  if (day === 0) {
    return '늦었다고 생각했을 때가 진짜 늦었다.\n지금 당장 오늘의 첫 문제를 풀어보세요! 🚀'
  }

  const solvedToday = algorithms.value.some(
    (a: any) => new Date(a.uploaded_at).toLocaleDateString('sv-SE') === today.value
  )

  if (!solvedToday) {
    return `🔥 어제까지 ${day}일 연속 풀이!\n 오늘 안 풀면 다시 리셋이 돼...`
  }

  if (day === 1) {
    return '🔥 1일째 연속 풀이중! 시작은 반이 아니다. 시작은 시작이다 👍'
  }
  
  if (day === 3) {
  return '🔥 3일 연속 달성! 작심삼일 OUT 💥'
}

  
  if (day === 7) {
    return '🔥 7일 연속 달성!\n원수는 직장에서 만난다. 킵고잉 💪'
  }
  
  if (day === 14) {
    return '🔥🔥 14일 연속 달성!\n일찍 일어나는 새는 피곤하다. 그걸 견뎌낸 당신 👑'
  }
  
  if (day === 30) {
    return '🔥🔥🔥 30일 연속 달성!\n이건 그냥 존경입니다 🏆'
  }

  if (day >= 15 && day <= 29) {
    return `🔥🔥 ${day}일째 연속 풀이 달리는 중!`
  }

  if (day > 30) {
    return `🔥🔥🔥 ${day}일째 연속 풀이 달리는 중!`
  }

  return `🔥 ${day}일째 연속 풀이 달리는 중!`
})



// 플랫폼 "직접 입력" 을 위함
const customPlatform = ref('')

watch([bojTier, bojLevel], () => {
  if (bojTier.value && bojLevel.value) {
    newAlgorithm.value.difficulty = `${bojTier.value} ${bojLevel.value}`
  }
})


watch(() => newAlgorithm.value.platform, (newVal, oldVal) => {
  if (newVal === oldVal) return

  // ✅ 수정 모달 열 때 platform 세팅 과정에서는 초기화 금지
  if (isOpeningEdit.value) return

  // 플랫폼을 사용자가 직접 바꿀 때만 초기화
  newAlgorithm.value.difficulty = ''
  bojTier.value = ''
  bojLevel.value = ''
})




onMounted(() => {
  loadAlgorithms()
})
</script>

<template>
  <div class="page-wrapper">
    <div class="content-container">

      <!-- Header Section -->
      <div class="header-section">
        <h2 class="text-2xl font-bold text-gray-800">알고리즘 관리</h2>
        <p class="text-sm text-gray-400 mt-1">Algorithm Problem Solving Tracker</p>
      </div>

      <!-- 1. Stats Dashboard (Assistant Bubble) -->
      <div class="message-item assistant">
        <div class="message-bubble assistant w-full">
            <span class="text-xs font-bold text-gray-400 mb-3 block">ALGORITHM DASHBOARD</span>
            
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                <!-- Streak Card (Custom Style) -->
                <div class="stat-item !p-5 !text-center flex flex-col justify-between items-center h-full bg-orange-50 border-orange-100">
                    <p class="text-[10px] font-bold text-orange-400 uppercase tracking-wider">CURRENT STREAK</p>
                    
                    <div class="flex justify-center my-2">
                      <div class="flex items-end gap-1 leading-none">
                        <span class="text-6xl font-bold text-orange-600 leading-none">
                          {{ currentStreak }}
                        </span>
                        <span class="text-2xl font-bold text-orange-400 mb-[6px] leading-none">
                          일
                        </span>
                      </div>
                    </div>



                    
                    <p class="text-xs text-orange-700 leading-relaxed whitespace-pre-wrap font-medium">
                        {{ streakMessage }}
                    </p>
                </div>

                <!-- Other Stats Grid -->
                <div class="grid grid-cols-2 gap-3">
                    <!-- Total -->
                    <div class="stat-item flex flex-col justify-center items-center">
                        <div class="flex items-center gap-1 mb-1">
                            <span class="text-xs text-gray-500">총 문제</span>
                            <Trophy size="12" class="text-blue-500" />
                        </div>
                        <p class="text-lg font-bold text-gray-800">{{ algorithms.length }}</p>
                    </div>

                    <!-- Difficulty Count (Total types) -->
                     <div class="stat-item flex flex-col justify-center items-center">
                        <div class="flex items-center gap-1 mb-1">
                            <span class="text-xs text-gray-500">난이도</span>
                            <Flame size="12" class="text-red-500" />
                        </div>
                        <p class="text-lg font-bold text-gray-800">{{ Object.keys(difficultyStats).length }}종</p>
                    </div>

                    <!-- SWEA -->
                    <div class="stat-item flex flex-col justify-center items-center">
                        <div class="flex items-center gap-1 mb-1">
                            <span class="text-xs text-gray-500">SWEA</span>
                            <Code2 size="12" class="text-purple-500" />
                        </div>
                        <p class="text-lg font-bold text-gray-800">{{ platformCountMap['SWEA'] || 0 }}</p>
                    </div>
                    
                    <!-- BOJ -->
                    <div class="stat-item flex flex-col justify-center items-center">
                        <div class="flex items-center gap-1 mb-1">
                            <span class="text-xs text-gray-500">백준</span>
                            <Code2 size="12" class="text-green-500" />
                        </div>
                        <p class="text-lg font-bold text-gray-800">{{ platformCountMap['백준'] || 0 }}</p>
                    </div>
                </div>
            </div>
        </div>
      </div>

      <!-- 2. Difficulty Stats (Assistant Bubble) -->
      <div class="message-item assistant">
        <div class="message-bubble assistant highlight-bubble w-full">
            <span class="text-xs font-bold text-blue-400 mb-2 block">DIFFICULTY BREAKDOWN</span>
             <div class="flex flex-wrap gap-2">
                <span
                  v-for="(count, diff) in difficultyStats"
                  :key="diff"
                  class="px-3 py-1 rounded-full text-xs font-medium border"
                  :class="[getDifficultyBadgeClass(String(diff)), 'border-transparent shadow-sm']"
                >
                  {{ diff }} <span class="opacity-60 ml-1">{{ count }}</span>
                </span>

                <span v-if="Object.keys(difficultyStats).length === 0" class="text-xs text-gray-400">
                  아직 기록이 없어요
                </span>
              </div>
        </div>
      </div>

      <!-- 3. Search & Table (Assistant Bubble) -->
      <div class="message-item assistant">
        <div class="message-bubble assistant w-full !p-0 overflow-hidden">
            <!-- Header & Search -->
            <div class="p-4 border-b border-gray-100 flex flex-col md:flex-row justify-between items-center gap-3 bg-gray-50/50">
                <div class="relative w-full md:max-w-md flex-1">
                    <Search class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size="16" />
                    <input
                      v-model="searchQuery"
                      type="text"
                      placeholder="문제 제목, 플랫폼 검색..."
                      class="w-full pl-10 pr-4 py-2 bg-white border border-gray-200 rounded-xl text-xs focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm"
                    />
                </div>
                <button 
                    @click="openCreateModal"
                    class="algorithm-add-btn">
                    <Plus size="14" />
                    문제 추가
                </button>
            </div>

            <!-- Table -->
            <div class="overflow-x-auto">
                <table class="w-full text-sm text-left">
                    <thead class="text-xs text-gray-500 uppercase bg-gray-50/30 border-b border-gray-100">
                        <tr>
                            <th class="px-6 py-3 font-medium">문제</th>
                            <th class="px-6 py-3 font-medium">플랫폼</th>
                            <th class="px-6 py-3 font-medium">언어</th>
                            <th class="px-6 py-3 font-medium">난이도</th>
                            <th class="px-6 py-3 font-medium">코드</th>
                            <th class="px-6 py-3 font-medium">날짜</th>
                            <th class="px-6 py-3 font-medium text-center">관리</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr v-if="loading">
                            <td colspan="7" class="px-6 py-8 text-center text-gray-400">데이터를 불러오는 중...</td>
                        </tr>
                        <tr v-else-if="algorithms.length === 0">
                            <td colspan="7" class="px-6 py-8 text-center text-gray-400">기록이 없습니다.</td>
                        </tr>
                        <tr v-else v-for="algo in paginatedAlgorithms" :key="algo.algo_id" class="border-b border-gray-50 hover:bg-gray-50/50 transition last:border-0">
                            <td class="px-6 py-4 font-medium text-gray-800 whitespace-pre-wrap">{{ algo.problem_title }}</td>
                            <td class="px-6 py-4">
                                <span class="px-2.5 py-1 bg-blue-50 text-blue-600 rounded-full text-xs font-medium">
                                  {{ algo.platform }}
                                </span>
                            </td>
                            <td class="px-6 py-4 text-gray-500">{{ algo.language }}</td>
                            <td class="px-6 py-4">
                                <span class="text-xs font-medium" :class="getDifficultyBadgeClass(algo.difficulty)">
                                  {{ algo.difficulty }}
                                </span>
                            </td>
                            <td class="px-6 py-4">
                                <button 
                                  v-if="algo.code" 
                                  @click="openCodePage(algo)"
                                  class="flex items-center gap-1 text-gray-400 hover:text-blue-500 transition" 
                                  title="코드 보기">
                                  <FileText size="14" />
                                </button>
                                <span v-else class="text-gray-300">-</span>
                            </td>
                            <td class="px-6 py-4 text-gray-400 text-xs">
                                {{ new Date(algo.uploaded_at).toLocaleDateString('sv-SE') }}
                            </td>
                            <td class="px-6 py-4 text-center">
                                <div class="flex items-center justify-center gap-2">
                                    <button @click="openEditModal(algo)" class="text-gray-400 hover:text-blue-500 transition">
                                        <Edit size="14" />
                                    </button>
                                    <button @click="deleteAlgorithm(algo.algo_id)" class="text-gray-400 hover:text-red-500 transition">
                                        <Trash2 size="14" />
                                    </button>
                                </div>
                            </td>
                        </tr>
                    </tbody>
                </table>
            </div>

            <!-- Pagination Controls -->
            <div v-if="totalPages > 1" class="p-6 border-t border-gray-200 bg-gray-50/50 flex justify-center items-center gap-2">
              <!-- First Page Button -->
              <button 
                @click="currentPage = 1" 
                :disabled="currentPage === 1"
                class="pagination-nav-btn"
                :class="currentPage === 1 ? 'disabled' : ''"
              >
                <ChevronsLeft size="16" />
              </button>

              <!-- Previous Page Button -->
              <button 
                @click="currentPage--" 
                :disabled="currentPage === 1"
                class="pagination-nav-btn"
                :class="currentPage === 1 ? 'disabled' : ''"
              >
                <ChevronLeft size="16" />
              </button>

              <!-- Page Number Buttons -->
              <div class="flex items-center gap-2">
                <button 
                    v-for="page in visiblePages" 
                    :key="page"
                    @click="currentPage = page"
                    class="pagination-page-btn"
                    :class="currentPage === page ? 'active' : ''"
                >
                    {{ page }}
                </button>
              </div>

              <!-- Next Page Button -->
              <button 
                @click="currentPage++" 
                :disabled="currentPage === totalPages"
                class="pagination-nav-btn"
                :class="currentPage === totalPages ? 'disabled' : ''"
              >
                <ChevronRight size="16" />
              </button>

              <!-- Last Page Button -->
              <button 
                @click="currentPage = totalPages" 
                :disabled="currentPage === totalPages"
                class="pagination-nav-btn"
                :class="currentPage === totalPages ? 'disabled' : ''"
              >
                <ChevronsRight size="16" />
              </button>
            </div>
        </div>
      </div>

    </div>

    <!-- Modal -->
    <div v-if="showModal" class="fixed inset-0 bg-black/30 backdrop-blur-sm flex items-center justify-center z-50 p-4">
      <div class="bg-white rounded-2xl shadow-xl w-full max-w-2xl max-h-[90vh] overflow-y-auto animate-fade-in-up">
        <div class="px-6 py-4 border-b border-gray-100 flex justify-between items-center bg-gray-50/50">
            <h3 class="font-bold text-gray-800">{{ isEditMode ? '문제 수정' : '문제 추가' }}</h3>
            <button @click="showModal = false" class="text-gray-400 hover:text-gray-600">
                <X size="20" />
            </button>
        </div>

        <form @submit.prevent="addAlgorithm" class="p-6 space-y-5">
            <!-- Form Content (Same logic, better styling) -->
             <div class="space-y-1.5">
                <label class="text-xs font-bold text-gray-500 ml-1">문제 제목</label>
                <textarea 
                  v-model="newAlgorithm.problem_title" 
                  required
                  rows="2"
                  placeholder="예: 백준 1753 - 최단경로"
                  class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm resize-none"
                ></textarea>
            </div>

            <div class="grid grid-cols-2 gap-4">
                <div class="space-y-1.5">
                    <label class="text-xs font-bold text-gray-500 ml-1">플랫폼</label>
                    <select
                        v-model="newAlgorithm.platform"
                        class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm appearance-none"
                    >
                        <option disabled value="">플랫폼 선택</option>
                        <option value="백준">백준</option>
                        <option value="SWEA">SWEA</option>
                        <option value="custom">직접 입력</option>
                    </select>
                    <input
                      v-if="newAlgorithm.platform === 'custom'"
                      v-model="customPlatform"
                      type="text"
                      placeholder="플랫폼 이름 (예: LeetCode)"
                      class="mt-2 w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm"
                    />
                </div>

                <div class="space-y-1.5">
                    <label class="text-xs font-bold text-gray-500 ml-1">언어</label>
                    <select 
                        v-model="newAlgorithm.language"
                        class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm appearance-none">
                        <option>Python</option>
                        <option>Java</option>
                        <option>C++</option>
                        <option>JavaScript</option>
                        <option>C</option>
                    </select>
                </div>
            </div>

            <div class="space-y-1.5">
                <label class="text-xs font-bold text-gray-500 ml-1">난이도</label>
                <!-- BOJ -->
                <div v-if="isBOJ" class="grid grid-cols-2 gap-3">
                    <select
                        v-model="bojTier"
                        class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm appearance-none"
                    >
                        <option disabled value="">티어 선택</option>
                        <option v-for="tier in bojTiers" :key="tier" :value="tier">{{ tier }}</option>
                    </select>
                    <select
                        v-model="bojLevel"
                        :disabled="!bojTier"
                        class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm appearance-none"
                    >
                        <option disabled value="">레벨</option>
                        <option v-for="level in bojLevels" :key="level" :value="level">{{ level }}</option>
                    </select>
                </div>
                <!-- SWEA -->
                <select
                  v-else-if="isSWEA"
                  v-model="newAlgorithm.difficulty"
                  class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm appearance-none"
                >
                  <option disabled value="">난이도 선택</option>
                  <option v-for="d in sweaDifficulties" :key="d" :value="d">{{ d }}</option>
                </select>
                <!-- Custom -->
                <input
                  v-else
                  v-model="newAlgorithm.difficulty"
                  type="text"
                  placeholder="난이도 직접 입력"
                  class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm"
                />
            </div>

            <div class="space-y-1.5">
                <label class="text-xs font-bold text-gray-500 ml-1">코드 파일</label>
                <div class="flex items-center gap-3">
                    <label class="flex items-center gap-2 px-4 py-3 bg-gray-50 text-gray-600 rounded-xl cursor-pointer hover:bg-gray-100 transition border border-gray-200 w-full justify-center">
                        <Upload size="18" />
                        <span class="text-sm font-medium">파일 선택 (.py, .java, .cpp, .js)</span>
                        <input 
                          type="file" 
                          accept=".py,.java,.cpp,.js" 
                          @change="handleFileUpload" 
                          class="hidden" />
                    </label>
                </div>
                <p v-if="fileName" class="text-sm text-green-600 flex items-center gap-1 font-medium mt-2 ml-1">
                    <CheckCircle2 size="14" />
                    {{ fileName }}
                </p>
            </div>

            <div class="flex gap-3 pt-2">
                <button 
                    type="button"
                    @click="showModal = false"
                    class="algorithm-action-btn cancel">
                    취소
                </button>
                <button 
                    type="submit"
                    class="algorithm-action-btn save">
                    {{ isEditMode ? '수정하기' : '추가하기' }}
                </button>
            </div>
        </form>
      </div>
    </div>

  </div>
</template>

<style scoped>
/* Page Layout */
.page-wrapper {
  width: 100%;
  min-height: 100%;
  background-color: white;
  display: flex;
  justify-content: center;
  padding-top: 2rem;
  padding-bottom: 4rem;
}

.content-container {
  width: 100%;
  max-width: 850px;
  padding: 0 1rem;
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.header-section {
  text-align: center;
  margin-bottom: 1rem;
}

/* Chat Bubbles */
.message-item {
  display: flex;
  width: 100%;
  gap: 12px;
}

.message-item.assistant {
  justify-content: flex-start;
}

.message-bubble {
  padding: 20px 24px;
  border-radius: 20px;
  border-bottom-left-radius: 4px;
  font-size: 15px;
  line-height: 1.6;
  box-shadow: 0 4px 10px -2px rgba(0, 0, 0, 0.05);
  background-color: #F3F4F6;
  color: #1F2937;
  border: 1px solid #E5E7EB;
}

.highlight-bubble {
  background-color: #EFF6FF;
  border-color: #DBEAFE;
}

/* Stats */
.stat-item {
    background-color: white;
    padding: 16px;
    border-radius: 16px;
    text-align: center;
    border: 1px solid #E5E7EB;
    box-shadow: 0 1px 2px rgba(0,0,0,0.05);
}

/* Animation */
@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

.animate-fade-in-up {
    animation: fadeInUp 0.2s ease-out forwards;
}

/* Button Animations */
.algorithm-add-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 6px 12px;
    background-color: #eff6ff;
    color: #3b82f6;
    border-radius: 9999px;
    font-size: 12px;
    font-weight: 700;
    transition: all 0.3s ease;
    cursor: pointer;
    border: none;
    white-space: nowrap;
}

.algorithm-add-btn:hover {
    font-size: 13px;
    font-weight: 800;
}

.algorithm-action-btn {
    flex: 1;
    padding: 12px;
    border-radius: 12px;
    font-size: 14px;
    font-weight: 700;
    transition: all 0.3s ease;
    cursor: pointer;
    border: none;
}

.algorithm-action-btn:hover {
    font-size: 15px;
    font-weight: 800;
}

.algorithm-action-btn.cancel {
    background-color: #f3f4f6;
    color: #4b5563;
}

.algorithm-action-btn.cancel:hover {
    background-color: #e5e7eb;
}

.algorithm-action-btn.save {
    background-color: #3b82f6;
    color: white;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
}

.algorithm-action-btn.save:hover {
    background-color: #2563eb;
    box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
}

/* Pagination Styles */
.pagination-nav-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 40px;
    height: 40px;
    padding: 8px;
    background-color: #eff6ff;
    color: #3b82f6;
    border-radius: 9999px;
    font-size: 14px;
    font-weight: 700;
    transition: all 0.3s ease;
    cursor: pointer;
    border: none;
}

.pagination-nav-btn:hover:not(.disabled) {
    background-color: #dbeafe;
    transform: scale(1.05);
}

.pagination-nav-btn.disabled {
    background-color: #eff6ff;
    color: #3b82f6;
    cursor: not-allowed;
    pointer-events: none;
}

.pagination-page-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    min-width: 40px;
    height: 40px;
    padding: 8px 12px;
    background-color: #eff6ff;
    color: #3b82f6;
    border-radius: 9999px;
    font-size: 14px;
    font-weight: 700;
    transition: all 0.3s ease;
    cursor: pointer;
    border: none;
}

.pagination-page-btn:hover:not(.active) {
    background-color: #dbeafe;
    transform: scale(1.05);
}

.pagination-page-btn.active {
    background-color: #3b82f6;
    color: white;
    box-shadow: 0 4px 6px -1px rgba(59, 130, 246, 0.3);
    transform: scale(1.1);
}
</style>

