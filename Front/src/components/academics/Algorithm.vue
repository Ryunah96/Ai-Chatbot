<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useAuth } from '../../stores/auth'
import api from '../../api'
import { Search, Code2, Trophy, Calendar, Plus, X, Edit, Trash2, Upload, FileText, Flame, CheckCircle2 } from 'lucide-vue-next'

// Vue 3 Composition API에서 반응형 변수(ref), 계산된 값(computed), 마운트 시 실행할 함수(onMounted)를 쓰려고 가져옴
// useAuth : Pinia 같은 곳에 만들어 둔 auth 스토어. 여기서 currentUser 같은 로그인된 유저 정보를 가져온다고 보면 됨
// api : api.get, api.post 등으로 백엔드 API 호출에 사용
// lucide-vue-next : UI에 표시할 각종 아이콘 컴포넌트


const props = defineProps<{
  userData: any
}>()
// 부모 컴포넌트에서 userData를 넘겨줄 수 있게 하는 부분

const { currentUser } = useAuth()
//  auth 스토어에서 currentUser를 꺼내옴.
//  currentUser.value.student_id 등을 사용해서 현재 로그인한 학생의 ID를 참조.

const searchQuery = ref('')
const algorithms = ref([])
const loading = ref(false)
const showModal = ref(false)
const isEditMode = ref(false)
const editingId = ref(null)
const newAlgorithm = ref({
  problem_title: '',
  platform: '백준',
  language: 'Python',
  difficulty: '실버',
  code: ''
})
const fileName = ref('')
const showCodeModal = ref(false)
const currentCode = ref('')
const currentProblemTitle = ref('')

// searchQuery : 검색창에 입력한 문자열.
// algorithms : 백엔드에서 불러온 알고리즘 풀이 기록 목록(배열).
// loading : 목록을 불러오는 동안 true, 끝나면 false → 로딩 문구 표시용.
// showModal : 추가/수정 모달(폼) 띄울지 여부.
// isEditMode : 지금 모달이 추가 모드인지 / 수정 모드인지 구분.
// editingId : 수정 중인 알고리즘의 algo_id 값 저장.
// newAlgorithm : 폼에 입력할 새 알고리즘 데이터를 담는 객체(문제명, 플랫폼, 언어, 난이도, 코드).
// fileName : 업로드한 파일 이름 표시용.
// showCodeModal : 코드 보기 모달 표시 여부.
// currentCode : 코드 모달에서 보여줄 코드 문자열.
// currentProblemTitle : 코드 모달의 제목(어떤 문제 코드인지).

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
// 현재 로그인한 학생의 알고리즘 풀이 목록을 백엔드에서 가져옴.

const openEditModal = (algo: any) => {
  isEditMode.value = true
  editingId.value = algo.algo_id
  newAlgorithm.value = {
    problem_title: algo.problem_title,
    platform: algo.platform,
    language: algo.language,
    difficulty: algo.difficulty,
    code: algo.code
  }
  fileName.value = '기존 코드 유지됨 (새 파일 업로드 시 덮어쓰기)'
  showModal.value = true
}
// 테이블의 수정 버튼을 눌렀을 때 실행. 현재 수정할 알고리즘의 정보를 newAlgorithm에 복사해서 폼에 채움.



const openCreateModal = () => {
  isEditMode.value = false
  editingId.value = null
  newAlgorithm.value = {
    problem_title: '',
    platform: '백준',
    language: 'Python',
    difficulty: '실버',
    code: ''
  }
  fileName.value = ''
  showModal.value = true
}
// 상단의 “문제 추가” 버튼을 눌렀을 때 실행. 폼 내용을 초기값으로 리셋.


const openCodeModal = (algo: any) => {
  if (!algo.code) return
  currentCode.value = algo.code
  currentProblemTitle.value = algo.problem_title
  showCodeModal.value = true
}
// 테이블에서 “코드 보기” 버튼 클릭 시 실행. 해당 알고리즘의 code와 problem_title을 모달용 상태에 넣고, 코드 모달을 띄움.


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
// 코드를 직접 텍스트로 입력하는 게 아니라 .py 파일을 업로드해서 그 내용을 문자열로 읽어오는 부분.
// FileReader로 파일 내용을 읽어 newAlgorithm.value.code에 저장.
// fileName에는 사용자가 선택한 파일 이름을 표시.


const addAlgorithm = async () => {
  if (!currentUser.value?.student_id) return
  
  if (!newAlgorithm.value.code) {
    alert('코드 파일을 업로드해주세요.')
    return
  }

  try {
    if (isEditMode.value && editingId.value) {
      // Update existing algorithm
      await api.put(`/algorithms/${editingId.value}/`, {
        problem_title: newAlgorithm.value.problem_title,
        platform: newAlgorithm.value.platform,
        language: newAlgorithm.value.language,
        difficulty: newAlgorithm.value.difficulty,
        code: newAlgorithm.value.code,
        student: currentUser.value.student_id
      })
      alert('알고리즘 문제가 수정되었습니다!')
    } else {
      // Create new algorithm
      await api.post(`/students/${currentUser.value.student_id}/algorithms/`, {
        problem_title: newAlgorithm.value.problem_title,
        platform: newAlgorithm.value.platform,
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
// 알고리즘 추가 / 수정 (서버 통신)
// 폼에서 추가/수정 버튼 눌렀을 때 실행.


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
// 삭제 버튼 클릭 -> confirm으로 한 번 더 물어본 뒤, DELETE 요청.
// 성공 시 알림 -> 목록 새로고침.


const getDifficultyColor = (difficulty: string) => {
  if (difficulty.includes('골드') || difficulty.includes('Gold')) return 'bg-yellow-100 text-yellow-700'
  if (difficulty.includes('실버') || difficulty.includes('Silver')) return 'bg-gray-200 text-gray-700'
  if (difficulty.includes('브론즈') || difficulty.includes('Bronze')) return 'bg-orange-100 text-orange-700'
  if (difficulty.includes('Level 3')) return 'bg-red-100 text-red-700'
  if (difficulty.includes('Level 2')) return 'bg-blue-100 text-blue-700'
  if (difficulty.includes('Level 1')) return 'bg-green-100 text-green-700'
  return 'bg-gray-100 text-gray-700'
// algo.difficulty 값에 따라 태그 배경색/글자색을 다르게 하기 위한 함수.
// 테이블에서 난이도 칩(동그란 label 같은 것)에 적용됨.
}

const filteredAlgorithms = computed(() =>
  algorithms.value.filter((algo: any) =>
    algo.problem_title.toLowerCase().includes(searchQuery.value.toLowerCase()) ||
    algo.platform.toLowerCase().includes(searchQuery.value.toLowerCase())
  )
)
// algorithms 전체 리스트에서
// problem_title 또는 platform이 searchQuery에 포함된 것만 필터링.


const currentStreak = computed(() => {
  if (algorithms.value.length === 0) return 0
  
  // Get unique dates when problems were solved
  const solvedDates = [...new Set(algorithms.value.map((a: any) => 
    a.uploaded_at.split('T')[0]
  ))].sort((a, b) => new Date(b).getTime() - new Date(a).getTime()) // Sort descending
  
  if (solvedDates.length === 0) return 0
  
  const today = new Date().toISOString().split('T')[0]
  const yesterday = new Date(Date.now() - 86400000).toISOString().split('T')[0]
  
  // If no problem solved today or yesterday, streak is 0
  if (solvedDates[0] !== today && solvedDates[0] !== yesterday) return 0
  
  let streak = 1
  let currentDate = new Date(solvedDates[0])
  
  for (let i = 1; i < solvedDates.length; i++) {
    const prevDate = new Date(solvedDates[i])
    const diffTime = Math.abs(currentDate.getTime() - prevDate.getTime())
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24))
    
    if (diffDays === 1) {
      streak++
      currentDate = prevDate
    } else {
      break
    }
  }
  
  return streak
})
// 연속 풀이 날짜(currentStreak) 계산


onMounted(() => {
  loadAlgorithms()
})
// 컴포넌트가 화면에 처음 나타날 때(mounted) 자동으로 loadAlgorithms() 실행. 페이지 들어가자마자 목록을 불러옴.

</script>

<template>
  <div class="max-w-6xl mx-auto pb-10">
    <div class="flex items-center justify-between mb-6">
      <h2 class="text-2xl text-gray-800">알고리즘 관리</h2>
      <button 
        @click="openCreateModal"
        class="flex items-center gap-2 px-4 py-2 bg-[#3396F4] text-white rounded-lg hover:bg-[#1976D2] transition">
        <Plus size="18" />
        문제 추가
      </button>
    </div>
    <!-- 가운데 정렬된 큰 컨테이너 안에 좌측은 섹션 제목, 우측은 “문제 추가” 버튼. -->


    <!-- 통계 -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
      <!-- Streak Card -->
      <div class="bg-white rounded-xl shadow-lg p-6 relative overflow-hidden group border border-orange-100 transition-all hover:shadow-xl">
        <!-- Background Decoration -->
        <div class="absolute right-0 top-0 w-32 h-32 bg-orange-50 rounded-full blur-3xl -mr-16 -mt-16 transition-all group-hover:bg-orange-100"></div>
        
        <div class="relative z-10 flex items-center justify-between h-full">
          <div>
            <p class="text-sm text-gray-500 font-medium mb-1">현재 연속 풀이</p>
            <div class="flex items-baseline gap-1">
              <span class="text-4xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-orange-500 to-red-600">
                {{ currentStreak }}
              </span>
              <span class="text-gray-600 font-medium">일째</span>
            </div>
            <p class="text-xs text-orange-500 font-medium mt-2 flex items-center gap-1">
              <Flame :size="12" class="fill-orange-500" />
              <span>열정이 불타오르고 있어요!</span>
            </p>
          </div>
          <div class="bg-orange-50 p-3 rounded-full group-hover:scale-110 transition-transform duration-300 shadow-sm">
            <Flame :size="28" class="text-orange-500 fill-orange-500" />
          </div>
        </div>
      </div>

      <div class="bg-gradient-to-br from-[#3396F4] to-[#1976D2] rounded-xl shadow-md p-6 text-white">
        <div class="flex items-center justify-between mb-2">
          <p class="text-sm text-blue-100">총 문제 풀이</p>
          <Trophy size="24" />
        </div>
        <p class="text-3xl mb-2">{{ algorithms.length }}문제</p>
        <p class="text-sm text-blue-100">누적 문제 수</p>
      </div>

      <div class="bg-gradient-to-br from-green-500 to-green-600 rounded-xl shadow-md p-6 text-white">
        <div class="flex items-center justify-between mb-2">
          <p class="text-sm text-green-100">백준</p>
          <Calendar size="24" />
        </div>
        <p class="text-3xl mb-2">{{ algorithms.filter((a: any) => a.platform === '백준').length }}문제</p>
        <p class="text-sm text-green-100">BOJ 풀이 수</p>
      </div>

      <div class="bg-gradient-to-br from-purple-500 to-purple-600 rounded-xl shadow-md p-6 text-white">
        <div class="flex items-center justify-between mb-2">
          <p class="text-sm text-purple-100">프로그래머스</p>
          <Code2 size="24" />
        </div>
        <p class="text-3xl mb-2">{{ algorithms.filter((a: any) => a.platform === '프로그래머스').length }}문제</p>
        <p class="text-sm text-purple-100">Programmers 풀이 수</p>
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
          class="w-full pl-12 pr-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#3396F4] focus:border-transparent outline-none bg-white"
        />
      </div>
    </div>

    <!-- 리스트 -->
    <div class="bg-white rounded-xl shadow-lg overflow-hidden">
      <div v-if="loading" class="p-8 text-center text-gray-500">
        Loading...
      </div>
      <div v-else-if="algorithms.length === 0" class="p-8 text-center text-gray-500">
        알고리즘 풀이 기록이 없습니다
      </div>
      <div v-else class="overflow-x-auto">
        <table class="w-full">
          <thead class="bg-gray-50 border-b border-gray-200">
            <tr>
              <th class="px-6 py-4 text-left text-sm text-gray-600">문제</th>
              <th class="px-6 py-4 text-left text-sm text-gray-600">사이트</th>
              <th class="px-6 py-4 text-left text-sm text-gray-600">언어</th>
              <th class="px-6 py-4 text-left text-sm text-gray-600">난이도</th>
              <th class="px-6 py-4 text-left text-sm text-gray-600">코드</th>
              <th class="px-6 py-4 text-left text-gray-600">날짜</th>
              <th class="px-6 py-4 text-center text-gray-600">관리</th>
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
                  :class="`px-3 py-1 rounded-full text-sm ${getDifficultyColor(algo.difficulty)}`"
                >
                  {{ algo.difficulty }}
                </span>
              </td>
              <td class="px-6 py-4">
                <button 
                  v-if="algo.code" 
                  @click="openCodeModal(algo)"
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
              class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]" />
          </div>

          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">플랫폼</label>
              <select 
                v-model="newAlgorithm.platform"
                class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]">
                <option>백준</option>
                <option>프로그래머스</option>
                <option>LeetCode</option>
                <option>Codeforces</option>
              </select>
            </div>

            <div>
              <label class="block text-sm font-medium text-gray-700 mb-1">언어</label>
              <select 
                v-model="newAlgorithm.language"
                class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]">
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
            <input 
              v-model="newAlgorithm.difficulty" 
              type="text" 
              required
              placeholder="예: 골드 4, Level 2"
              class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]" />
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">코드 파일 (.py)</label>
            <div class="flex items-center gap-3">
              <label class="flex items-center gap-2 px-4 py-2 bg-gray-100 text-gray-700 rounded-lg cursor-pointer hover:bg-gray-200 transition border border-gray-300">
                <Upload size="18" />
                파일 선택
                <input 
                  type="file" 
                  accept=".py" 
                  @change="handleFileUpload" 
                  class="hidden" />
              </label>
              <span v-if="fileName" class="text-sm text-green-600 flex items-center gap-1 font-medium">
                <CheckCircle2 size="16" />
                {{ fileName }}
              </span>
              <span v-else class="text-sm text-gray-400">선택된 파일 없음</span>
            </div>
            <p class="text-xs text-gray-500 mt-1 ml-1">* Python 파일(.py)만 업로드 가능합니다.</p>
          </div>

          <div class="flex gap-3 mt-6">
            <button 
              type="submit"
              class="flex-1 px-4 py-2 bg-[#3396F4] text-white rounded-lg hover:bg-[#1976D2] transition">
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

    <!-- Code View Modal -->
    <div v-if="showCodeModal" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
      <div class="bg-white rounded-xl shadow-2xl w-full max-w-4xl max-h-[90vh] flex flex-col">
        <div class="flex items-center justify-between p-4 border-b">
          <h3 class="text-xl font-semibold text-gray-800 flex items-center gap-2">
            <Code2 size="24" class="text-[#3396F4]" />
            {{ currentProblemTitle }}
          </h3>
          <button @click="showCodeModal = false" class="text-gray-500 hover:text-gray-700 transition">
            <X size="24" />
          </button>
        </div>
        
        <div class="p-0 overflow-auto bg-[#1e1e1e] flex-1">
          <pre class="text-gray-300 font-mono text-sm p-4 leading-relaxed"><code>{{ currentCode }}</code></pre>
        </div>

        <div class="p-4 border-t bg-gray-50 flex justify-end">
          <button 
            @click="showCodeModal = false"
            class="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition">
            닫기
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
