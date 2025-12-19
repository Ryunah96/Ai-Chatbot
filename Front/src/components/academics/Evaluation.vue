<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useAuth } from '../../stores/auth'
import api from '../../api'
import { Target, TrendingUp, Award, XCircle, CheckCircle2, Plus, X, Edit, Trash2 } from "lucide-vue-next"

// ref, computed: 반응형 데이터 + 계산된 값
// onMounted: 컴포넌트 렌더 직후 실행
// useAuth: 로그인된 학생 정보 사용
// api: Axios 래퍼 — 백엔드 평가 API 호출
// lucide 아이콘: UI용


// Props — 부모 컴포넌트에서 전달받은 학생 정보 -> (유저 식별, 상단 데이터 등에서 사용 가능)
const props = defineProps<{
  userData: any
}>()

// Pinia Store - 로그인된 사용자 데이터
const { currentUser } = useAuth()

const evaluations = ref([]) // 평가 기록 리스트
const loading = ref(false) // 로딩 상태
const showModal = ref(false) // 모달 열림 여부
const isEditMode = ref(false) // 수정 모드인지 여부
const editingId = ref(null)  // 수정할 evaluation_id 저장


// 신규 평가 입력 폼 기본값
const newEvaluation = ref({
  subject: '',
  evaluation_type: '월말 평가',
  date: new Date().toISOString().split('T')[0],
  score: null as number | null,
  passed: null as boolean | null
})


// 평가 목록 불러오기 (GET) -> /students/{student_id}/evaluations/
const loadEvaluations = async () => {
  if (!currentUser.value?.student_id) return
  
  loading.value = true
  try {
    const response = await api.get(`/students/${currentUser.value.student_id}/evaluations/`)
    evaluations.value = response.data
  } catch (error) {
    console.error('Failed to load evaluations:', error)
  } finally {
    loading.value = false
  }
}

// 수정 모달 열기 -> 기존 평가 데이터 newEvaluation에 복사, edit 모드 활성화
const openEditModal = (evaluation: any) => {
  isEditMode.value = true
  editingId.value = evaluation.evaluation_id
  newEvaluation.value = {
    subject: evaluation.subject,
    evaluation_type: evaluation.evaluation_type,
    date: evaluation.date,
    score: evaluation.score,
    passed: evaluation.passed
  }
  showModal.value = true
}


// 신규 추가 모달 열기 (초기값 세팅) -> 입력창을 초기화한 뒤 모달 표시
const openCreateModal = () => {
  isEditMode.value = false
  editingId.value = null
  newEvaluation.value = {
    subject: '',
    evaluation_type: '월말 평가',
    date: new Date().toISOString().split('T')[0],
    score: null,
    passed: null
  }
  showModal.value = true
}


//  신규/수정 저장 처리 (POST / PUT) -> isEditMode에 따라 POST 또는 PUT 전송
const addEvaluation = async () => {
  if (!currentUser.value?.student_id) return
  
  try {
    if (isEditMode.value && editingId.value) {
      // 기존 평가 수정 (PUT)
      await api.put(`/evaluations/${editingId.value}/`, {
        subject: newEvaluation.value.subject,
        evaluation_type: newEvaluation.value.evaluation_type,
        date: newEvaluation.value.date,
        score: newEvaluation.value.score,
        passed: newEvaluation.value.passed,
        student: currentUser.value.student_id
      })
      alert('평가가 수정되었습니다!')
    } else {
      // 신규 평가 추가 생성 (POST)
      await api.post(`/students/${currentUser.value.student_id}/evaluations/`, {
        subject: newEvaluation.value.subject,
        evaluation_type: newEvaluation.value.evaluation_type,
        date: newEvaluation.value.date,
        score: newEvaluation.value.score,
        passed: newEvaluation.value.passed
      })
      alert('평가가 추가되었습니다!')
    }
    
    // 폼 초기화 + 모달 닫기 + 목록 재로딩
    showModal.value = false
    newEvaluation.value = {
      subject: '',
      evaluation_type: '월말 평가',
      date: new Date().toISOString().split('T')[0],
      score: null,
      passed: null
    }
    await loadEvaluations()
  } catch (error) {
    console.error('Failed to save evaluation:', error)
    alert('평가 저장 실패')
  }
}

// 평가 삭제 (DELETE)
const deleteEvaluation = async (id: number) => {
  if (!confirm('정말 삭제하시겠습니까?')) return
  
  try {
    await api.delete(`/evaluations/${id}/`)
    alert('평가가 삭제되었습니다!')
    await loadEvaluations()
  } catch (error) {
    console.error('Failed to delete evaluation:', error)
    alert('삭제 실패')
  }
}

/* ---------------------------------------------------------
 Summary (계산된 값)
   - 합격 수
   - 불합격 수
   - 합격률 %
--------------------------------------------------------- */

const passedCount = computed(() => evaluations.value.filter((e: any) => e.passed === true).length)
const failedCount = computed(() => evaluations.value.filter((e: any) => e.passed === false).length)
const passRate = computed(() => {
  const total = evaluations.value.length
  return total > 0 ? Math.round((passedCount.value / total) * 100) : 0
})
// 전체 평가 중 합격 비율 계산


// 컴포넌트 로드시 자동 실행
onMounted(() => {
  loadEvaluations()
})
</script>

<template>
  <div class="max-w-6xl mx-auto pb-10">
    <div class="flex items-center justify-between mb-8">
      <h2 class="saas-title text-2xl">평가 결과</h2>
      <button 
        @click="openCreateModal"
        class="flex items-center gap-2 px-4 py-2 btn-primary rounded-lg transition">
        <Plus size="18" />
        평가 추가
      </button>
    </div>

    <!-- Summary Cards -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
      <div class="saas-card p-5">
        <div class="flex items-center justify-between mb-4">
          <p class="text-[var(--text-muted)] text-sm font-medium">전체 평가</p>
          <div class="p-2 bg-blue-50 rounded-lg">
            <Target size="18" class="text-[var(--primary-blue)]" />
          </div>
        </div>
        <p class="text-3xl font-bold text-[var(--text-title)]">{{ evaluations.length }}</p>
      </div>

      <div class="saas-card p-5">
        <div class="flex items-center justify-between mb-4">
          <p class="text-[var(--text-muted)] text-sm font-medium">합격률</p>
          <div class="p-2 bg-green-50 rounded-lg">
            <TrendingUp size="18" class="text-green-500" />
          </div>
        </div>
        <p class="text-3xl font-bold text-[var(--text-title)]">{{ passRate }}%</p>
      </div>

      <div class="saas-card p-5">
        <div class="flex items-center justify-between mb-4">
          <p class="text-[var(--text-muted)] text-sm font-medium">합격</p>
          <div class="p-2 bg-green-50 rounded-lg">
            <CheckCircle2 size="18" class="text-green-500" />
          </div>
        </div>
        <p class="text-3xl font-bold text-[var(--text-title)]">{{ passedCount }}</p>
      </div>

      <div class="saas-card p-5">
        <div class="flex items-center justify-between mb-4">
          <p class="text-[var(--text-muted)] text-sm font-medium">불합격</p>
          <div class="p-2 bg-red-50 rounded-lg">
            <XCircle size="18" class="text-red-500" />
          </div>
        </div>
        <p class="text-3xl font-bold text-[var(--text-title)]">{{ failedCount }}</p>
      </div>
    </div>

    <!-- Table -->
    <div class="saas-card !p-0 overflow-hidden">
      <div class="p-4 bg-gray-50 border-b border-[var(--border-light)]">
        <h3 class="saas-title text-sm">평가 기록 상세</h3>
      </div>
      <div v-if="loading" class="p-8 text-center text-gray-500">
        Loading...
      </div>
      <div v-else-if="evaluations.length === 0" class="p-8 text-center text-gray-500">
        평가 기록이 없습니다
      </div>
      <table v-else class="w-full text-sm">
        <thead class="bg-gray-50/50 border-b border-[var(--border-light)]">
          <tr>
            <th class="px-6 py-4 text-left text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">날짜</th>
            <th class="px-6 py-4 text-left text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">과목</th>
            <th class="px-6 py-4 text-left text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">유형</th>
            <th class="px-6 py-4 text-left text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">점수</th>
            <th class="px-6 py-4 text-left text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">합격 여부</th>
            <th class="px-6 py-4 text-center text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">관리</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="evaluation in evaluations" :key="evaluation.evaluation_id" class="hover:bg-gray-50 border-b">
            <td class="px-6 py-3">{{ evaluation.date }}</td>
            <td class="px-6 py-3 font-medium">{{ evaluation.subject }}</td>
            <td class="px-6 py-3">{{ evaluation.evaluation_type }}</td>
            <td class="px-6 py-3">
              <span v-if="evaluation.score !== null">{{ evaluation.score }}점</span>
              <span v-else class="text-gray-400">미응시</span>
            </td>
            <td class="px-6 py-3">
              <span v-if="evaluation.passed === true" class="px-3 py-1 bg-green-100 text-green-600 rounded-full font-medium">
                합격
              </span>
              <span v-else-if="evaluation.passed === false" class="px-3 py-1 bg-red-100 text-red-600 rounded-full font-medium">
                불합격
              </span>
              <span v-else class="px-3 py-1 bg-gray-100 text-gray-600 rounded-full font-medium">
                -
              </span>
            </td>
            <td class="px-6 py-3 text-center">
              <div class="flex items-center justify-center gap-2">
                <button 
                  @click="openEditModal(evaluation)"
                  class="p-1.5 text-blue-600 hover:bg-blue-50 rounded-lg transition"
                  title="수정">
                  <Edit size="16" />
                </button>
                <button 
                  @click="deleteEvaluation(evaluation.evaluation_id)"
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

    <!-- Add/Edit Modal -->
    <div v-if="showModal" class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div class="bg-white rounded-xl shadow-2xl p-6 w-full max-w-md">
        <div class="flex items-center justify-between mb-4">
          <h3 class="text-xl font-semibold text-gray-800">{{ isEditMode ? '평가 수정' : '평가 추가' }}</h3>
          <button @click="showModal = false" class="text-gray-500 hover:text-gray-700">
            <X size="24" />
          </button>
        </div>

        <form @submit.prevent="addEvaluation" class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">과목</label>
            <input 
              v-model="newEvaluation.subject" 
              type="text" 
              required
              placeholder="예: Python 기초"
              class="saas-input" />
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">평가 유형</label>
            <select 
              v-model="newEvaluation.evaluation_type"
              class="saas-input">
              <option>월말 평가</option>
              <option>과목 평가</option>
            </select>
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">날짜</label>
            <input 
              v-model="newEvaluation.date" 
              type="date" 
              required
              class="saas-input" />
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">점수 (선택)</label>
            <input 
              v-model.number="newEvaluation.score" 
              type="number" 
              min="0"
              max="100"
              placeholder="0-100"
              class="saas-input" />
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">합격 여부</label>
            <select 
              v-model="newEvaluation.passed"
              class="saas-input">
              <option :value="null">-</option>
              <option :value="true">합격</option>
              <option :value="false">불합격</option>
            </select>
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
