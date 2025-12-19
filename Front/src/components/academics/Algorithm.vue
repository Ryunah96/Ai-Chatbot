<script setup lang="ts">
import { ref, computed, onMounted, watch, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '../../stores/auth'
import api from '../../api'
import { Search, Code2, Trophy, Calendar, Plus, X, Edit, Trash2, Upload, FileText, Flame, CheckCircle2 } from 'lucide-vue-next'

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

const filteredAlgorithms = computed(() =>
  algorithms.value.filter((algo: any) =>
    algo.problem_title.toLowerCase().includes(searchQuery.value.toLowerCase()) ||
    algo.platform.toLowerCase().includes(searchQuery.value.toLowerCase())
  )
)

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
    algorithms.value.map((a: any) => a.uploaded_at.split('T')[0])
  )].sort((a, b) => new Date(b).getTime() - new Date(a).getTime())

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

const today = new Date().toISOString().split('T')[0]

const streakMessage = computed(() => {
  if (currentStreak.value === 0) {
    return '늦었다고 생각했을 때가 진짜 늦었다.\n지금 당장 오늘의 첫 문제를 풀어보세요! 🚀'
  }

  const solvedToday = algorithms.value.some(
    (a: any) => a.uploaded_at?.split('T')[0] === today
  )

  const day = currentStreak.value

  if (!solvedToday) {
    return `🔥 어제까지 ${day}일 연속 풀이!\n오늘 안 풀면 다시 리셋이 돼...`
  }

  if (day === 30) {
    return '🔥🔥🔥 30일 연속 달성!\n이건 그냥 존경입니다 🏆'
  }

  if (day === 14) {
    return '🔥🔥 14일 연속 달성!\n일찍 일어나는 새는 피곤하다.\n그걸 견뎌낸 당신 👑'
  }

  if (day === 7) {
    return '🔥 7일 연속 달성!\n원수는 직장에서 만난다. 킵고잉 💪'
  }

  if (day === 3) {
    return '🔥 3일 연속 달성!\n작심삼일 OUT 👍'
  }

  if (day === 1) {
    return '🔥 1일째 연속 풀이중!\n시작은 반이 아니다. 시작은 시작이다 👍'
  }

  if (day >= 15 && day <= 29) {
  return `🔥🔥 ${day}일째 연속 풀이 달리는 중!`
}

  if (day > 30) {
    return `🔥🔥🔥 ${day}일째 연속 풀이 달리는 중!`
  }

  // 2, 4–6, 8–13일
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

  <div class="max-w-6xl mx-auto pb-10">
    <div class="flex items-center justify-between mb-8">
      <h2 class="saas-title text-2xl">알고리즘 관리</h2>
      <button 
        @click="openCreateModal"
        class="flex items-center gap-2 px-4 py-2 btn-primary rounded-lg transition">
        <Plus size="18" />
        문제 추가
      </button>
    </div>
    <!-- 가운데 정렬된 큰 컨테이너 안에 좌측은 섹션 제목, 우측은 “문제 추가” 버튼. -->


    <!-- 통계 -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
      <!-- Streak Card -->
      <div class="saas-card !p-5">
        <p class="text-[var(--text-muted)] text-sm mb-2 font-medium">현재 연속 풀이</p>

        <!-- 숫자 영역 -->
        <div class="flex items-end gap-1 mb-4">
          <span
            :class="[
              'text-4xl font-bold',
              currentStreak > 0 ? 'text-orange-500' : 'text-gray-400'
            ]"
          >
            {{ currentStreak }}
          </span>
          <span class="text-[var(--text-muted)] text-base font-medium mb-1">일</span>
        </div>

        <!-- 🔥 메시지 -->
        <div class="bg-orange-50 p-3 rounded-lg border border-orange-100">
          <p class="text-xs leading-relaxed">
            <span class="font-bold text-orange-600 block mb-1">
              {{ streakMessage.split('\n')[0] }}
            </span>
            <span class="text-orange-800 opacity-70">
              {{ streakMessage.split('\n').slice(1).join('\n') }}
            </span>
          </p>
        </div>
      </div>


      <div class="saas-card p-5 bg-gradient-to-br from-[var(--primary-blue)] to-[var(--primary-blue-hover)] border-none">
        <div class="flex items-center justify-between mb-4">
          <p class="text-sm text-blue-50 font-medium opacity-80">총 문제 풀이</p>
          <div class="p-2 bg-white/10 rounded-lg">
            <Trophy size="18" class="text-white" />
          </div>
        </div>
        <p class="text-3xl font-bold text-white mb-1">{{ algorithms.length }}문제</p>
        <p class="text-xs text-blue-50 opacity-60">누적 문제 수</p>
      </div>

      <div class="saas-card p-5 bg-gradient-to-br from-green-500 to-green-600 border-none">
        <div class="flex items-center justify-between mb-4">
          <p class="text-sm text-green-50 font-medium opacity-80">백준</p>
          <div class="p-2 bg-white/10 rounded-lg">
            <Code2 size="18" class="text-white" />
          </div>
        </div>
        <p class="text-3xl font-bold text-white mb-1">{{ platformCountMap['백준'] || 0 }}문제</p>
        <p class="text-xs text-green-50 opacity-60">백준 풀이 수</p>
      </div>

      <div class="saas-card p-5 bg-gradient-to-br from-purple-500 to-purple-600 border-none">
        <div class="flex items-center justify-between mb-4">
          <p class="text-sm text-purple-50 font-medium opacity-80">SWEA</p>
          <div class="p-2 bg-white/10 rounded-lg">
            <Code2 size="18" class="text-white" />
          </div>
        </div>
        <p class="text-3xl font-bold text-white mb-1">{{ platformCountMap['SWEA'] || 0 }}문제</p>
        <p class="text-xs text-purple-50 opacity-60">SWEA 풀이 수</p>
      </div>
    </div>

    <!-- 난이도별 통계 -->
    <div class="saas-card mb-8">
      <p class="text-sm font-semibold text-[var(--text-title)] mb-4">난이도별 풀이 통계</p>

      <div class="flex flex-wrap gap-2">
        <span
          v-for="(count, diff) in difficultyStats"
          :key="diff"
          class="px-3 py-1 rounded-full text-sm"
          :class="getDifficultyBadgeClass(String(diff))"
        >
          {{ diff }} · {{ count }}문제
        </span>

        <span v-if="Object.keys(difficultyStats).length === 0" class="text-sm text-gray-400">
          아직 기록이 없어요
        </span>
      </div>
    </div>


    <!-- 검색 -->
    <div class="mb-6">
      <div class="relative">
        <Search class="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400" size="20" />
        <input
          v-model="searchQuery"
          type="text"
          placeholder="문제 제목이나 플랫폼으로 검색..."
          class="saas-input pl-12 h-12"
        />
      </div>
    </div>

    <!-- 리스트 -->
    <div class="saas-card !p-0 overflow-hidden">
      <div class="p-4 bg-gray-50 border-b border-[var(--border-light)]">
        <h3 class="saas-title text-sm">알고리즘 풀이 기록</h3>
      </div>
      <div v-if="loading" class="p-8 text-center text-gray-500">
        Loading...
      </div>
      <div v-else-if="algorithms.length === 0" class="p-8 text-center text-gray-500">
        알고리즘 풀이 기록이 없습니다
      </div>
      <div v-else class="overflow-x-auto">
        <table class="w-full">
          <thead class="bg-gray-50/50 border-b border-[var(--border-light)]">
            <tr>
              <th class="px-6 py-4 text-left text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">문제</th>
              <th class="px-6 py-4 text-left text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">사이트</th>
              <th class="px-6 py-4 text-left text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">언어</th>
              <th class="px-6 py-4 text-left text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">난이도</th>
              <th class="px-6 py-4 text-left text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">코드</th>
              <th class="px-6 py-4 text-left text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">날짜</th>
              <th class="px-6 py-4 text-center text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">관리</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-200">
            <tr
              v-for="algo in filteredAlgorithms"
              :key="algo.algo_id"
              class="hover:bg-gray-50 transition-colors"
            >
              <td class="px-6 py-4">
                <p class="text-gray-800">{{ algo.problem_title }}</p>
              </td>
              <td class="px-6 py-4">
                <span class="px-3 py-1 bg-blue-100 text-blue-700 rounded-full text-sm">
                  {{ algo.platform }}
                </span>
              </td>
              <td class="px-6 py-4 text-gray-600">{{ algo.language }}</td>
              <td class="px-6 py-4">
                <span
                  class="px-3 py-1 rounded-full text-sm"
                  :class="getDifficultyBadgeClass(algo.difficulty)"
                >
                  {{ algo.difficulty }}
                </span>


              </td>
              <td class="px-6 py-4">
                <button 
                  v-if="algo.code" 
                  @click="openCodePage(algo)"
                  class="flex items-center gap-1 text-green-600 hover:text-green-800 transition px-2 py-1 rounded hover:bg-green-50" 
                  title="코드 보기">
                  <FileText size="16" />
                  <span class="text-xs font-medium">보기</span>
                </button>
                <span v-else class="text-gray-400 text-xs">-</span>
              </td>
              <td class="px-6 py-4 text-gray-600 text-sm">{{ algo.uploaded_at?.split('T')[0] }}</td>
              <td class="px-6 py-4 text-center">
                <div class="flex items-center justify-center gap-2">
                  <button 
                    @click="openEditModal(algo)"
                    class="p-1.5 text-blue-600 hover:bg-blue-50 rounded-lg transition"
                    title="수정">
                    <Edit size="16" />
                  </button>
                  <button 
                    @click="deleteAlgorithm(algo.algo_id)"
                    class="p-1.5 text-red-600 hover:bg-red-50 rounded-lg transition"
                    title="삭제">
                    <Trash2 size="16" />
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Add/Edit Modal -->
    <div v-if="showModal" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div class="bg-white rounded-xl shadow-2xl p-6 w-full max-w-2xl max-h-[90vh] overflow-y-auto">
        <div class="flex items-center justify-between mb-4">
          <h3 class="text-xl font-semibold text-gray-800">{{ isEditMode ? '알고리즘 문제 수정' : '알고리즘 문제 추가' }}</h3>
          <button @click="showModal = false" class="text-gray-500 hover:text-gray-700">
            <X size="24" />
          </button>
        </div>

        <form @submit.prevent="addAlgorithm" class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">문제 제목</label>
            <input 
              v-model="newAlgorithm.problem_title" 
              type="text" 
              required
              placeholder="예: 백준 1753 - 최단경로"
              class="saas-input" />
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">플랫폼</label>

              <select
                v-model="newAlgorithm.platform"
                class="saas-input"
              >
                <option disabled value="">플랫폼 선택</option>
                <option value="백준">백준</option>
                <option value="SWEA">SWEA</option>
                <option value="custom">직접 입력</option>
              </select>

              <div v-if="newAlgorithm.platform === 'custom'" class="mt-2">
                <input
                  v-model="customPlatform"
                  type="text"
                  placeholder="플랫폼 이름을 입력하세요 (예: LeetCode)"
                  class="saas-input"
                />
              </div>
            </div>


            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">언어</label>
              <select 
                v-model="newAlgorithm.language"
                class="saas-input">
                <option>Python</option>
                <option>Java</option>
                <option>C++</option>
                <option>JavaScript</option>
                <option>C</option>
              </select>
            </div>
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">난이도</label>

            <!-- 백준 -->
            <div v-if="isBOJ" class="grid grid-cols-2 gap-3">
              <!-- 티어 -->
              <select
                v-model="bojTier"
                class="saas-input"
              >
                <option disabled value="">티어 선택</option>
                <option v-for="tier in bojTiers" :key="tier" :value="tier">
                  {{ tier }}
                </option>
              </select>

              <!-- 레벨 -->
              <select
                v-model="bojLevel"
                :disabled="!bojTier"
                class="saas-input"
              >
                <option disabled value="">레벨</option>
                <option v-for="level in bojLevels" :key="level" :value="level">
                  {{ level }}
                </option>
              </select>
            </div>

            <!-- SWEA -->
            <select
              v-else-if="isSWEA"
              v-model="newAlgorithm.difficulty"
              class="saas-input"
            >
              <option disabled value="">난이도 선택</option>
              <option v-for="d in sweaDifficulties" :key="d" :value="d">
                {{ d }}
              </option>
            </select>

            <!-- 기타 플랫폼 -->
            <input
              v-else
              v-model="newAlgorithm.difficulty"
              type="text"
              placeholder="난이도를 직접 입력하세요"
              class="saas-input"
            />
          </div>


          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">코드 파일</label>
            <div class="flex items-center gap-3">
              <label class="flex items-center gap-2 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg cursor-pointer hover:bg-gray-200 transition border border-gray-300">
                <Upload size="18" />
                파일 선택
                <input 
                  type="file" 
                  accept=".py,.java,.cpp,.js" 
                  @change="handleFileUpload" 
                  class="hidden" />
              </label>
              <span v-if="fileName" class="text-sm text-green-600 flex items-center gap-1 font-medium">
                <CheckCircle2 size="16" />
                {{ fileName }}
              </span>
              <span v-else class="text-sm text-gray-400">선택된 파일 없음</span>
            </div>
            <p class="text-xs text-gray-500 mt-1 ml-1">
              * Python(.py), Java(.java), C++(.cpp), JavaScript(.js) 파일 업로드 가능
            </p>
          </div>


          <div class="flex gap-3 mt-6">
            <button 
              type="submit"
              class="flex-1 px-4 py-2 btn-primary rounded-lg transition">
              {{ isEditMode ? '수정' : '추가' }}
            </button>
            <button 
              type="button"
              @click="showModal = false"
              class="flex-1 px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition">
              취소
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>
