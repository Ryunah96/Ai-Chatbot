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
  evaluation_type: '',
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
    evaluation_type: '',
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

// 점수에 따라 합격 여부 자동 설정
// 60점 이상: 합격, 60점 미만: 불합격
import { watch } from 'vue'
watch(() => newEvaluation.value.score, (newScore) => {
  if (newScore !== null && newScore !== undefined && newScore !== '') {
    let scoreNum = Number(newScore)
    
    // 0~100 범위 제한
    if (scoreNum < 0) {
      scoreNum = 0
      newEvaluation.value.score = 0
    } else if (scoreNum > 100) {
      scoreNum = 100
      newEvaluation.value.score = 100
    }

    if (scoreNum >= 60) {
      newEvaluation.value.passed = true
    } else {
      newEvaluation.value.passed = false
    }
  } else {
    newEvaluation.value.passed = null
  }
})
</script>

<template>
  <div class="page-wrapper">
    <div class="content-container">

      <!-- Header Section -->
      <div class="header-section">
        <h2 class="text-2xl font-bold text-gray-800">평가 관리</h2>
        <p class="text-sm text-gray-400 mt-1">Evaluation Results & Analysis</p>
      </div>

      <!-- 1. Stats Dashboard (Assistant Bubble) -->
      <div class="message-item assistant">
        <div class="message-bubble assistant w-full">
            <span class="text-xs font-bold text-gray-400 mb-3 block">EVALUATION DASHBOARD</span>
            
            <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
                <!-- 전체 평가 -->
                <div class="stat-item">
                    <div class="flex items-center justify-center gap-2 mb-2">
                        <span class="text-xs text-gray-500">전체 평가</span>
                        <Target size="14" class="text-blue-500" />
                    </div>
                    <p class="text-xl font-bold text-gray-800">
                        {{ evaluations.length }}
                    </p>
                </div>

                <!-- 합격률 -->
                <div class="stat-item">
                    <div class="flex items-center justify-center gap-2 mb-2">
                        <span class="text-xs text-gray-500">합격률</span>
                        <TrendingUp size="14" class="text-green-500" />
                    </div>
                    <p class="text-xl font-bold text-gray-800">
                        {{ passRate }}%
                    </p>
                </div>

                <!-- 합격 -->
                <div class="stat-item">
                    <div class="flex items-center justify-center gap-2 mb-2">
                        <span class="text-xs text-gray-500">합격</span>
                        <CheckCircle2 size="14" class="text-green-500" />
                    </div>
                    <p class="text-xl font-bold text-gray-800">
                        {{ passedCount }}
                    </p>
                </div>

                <!-- 불합격 -->
                <div class="stat-item">
                    <div class="flex items-center justify-center gap-2 mb-2">
                        <span class="text-xs text-gray-500">불합격</span>
                        <XCircle size="14" class="text-red-500" />
                    </div>
                    <p class="text-xl font-bold text-gray-800">
                        {{ failedCount }}
                    </p>
                </div>
            </div>
        </div>
      </div>

      <!-- 2. Evaluation Table (Assistant Bubble) -->
      <div class="message-item assistant">
        <div class="message-bubble assistant w-full !p-0 overflow-hidden">
            <!-- Table Header Action -->
            <div class="p-4 border-b border-gray-100 flex justify-between items-center bg-gray-50/50">
                <span class="text-xs font-bold text-gray-400">HISTORY LOG</span>
                <button 
                    @click="openCreateModal"
                    class="evaluation-add-btn">
                    <Plus size="14" />
                    평가 추가
                </button>
            </div>

            <!-- Table Content -->
            <div class="overflow-x-auto">
                <table class="w-full text-sm text-left">
                    <thead class="text-xs text-gray-500 uppercase bg-gray-50/30 border-b border-gray-100">
                        <tr>
                            <th class="px-6 py-3 font-medium">날짜</th>
                            <th class="px-6 py-3 font-medium">과목</th>
                            <th class="px-6 py-3 font-medium">유형</th>
                            <th class="px-6 py-3 font-medium">점수</th>
                            <th class="px-6 py-3 font-medium">결과</th>
                            <th class="px-6 py-3 font-medium text-center">관리</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr v-if="loading">
                            <td colspan="6" class="px-6 py-8 text-center text-gray-400">데이터를 불러오는 중...</td>
                        </tr>
                        <tr v-else-if="evaluations.length === 0">
                            <td colspan="6" class="px-6 py-8 text-center text-gray-400">평가 기록이 없습니다.</td>
                        </tr>
                        <tr v-else v-for="evaluation in evaluations" :key="evaluation.evaluation_id" class="border-b border-gray-50 hover:bg-gray-50/50 transition last:border-0">
                            <td class="px-6 py-4 font-medium text-gray-700">{{ evaluation.date }}</td>
                            <td class="px-6 py-4 font-medium text-gray-800">{{ evaluation.subject }}</td>
                            <td class="px-6 py-4 text-gray-500">{{ evaluation.evaluation_type }}</td>
                            <td class="px-6 py-4">
                                <span v-if="evaluation.score !== null" class="font-bold text-gray-700">{{ evaluation.score }}점</span>
                                <span v-else class="text-gray-400 text-xs">미응시</span>
                            </td>
                            <td class="px-6 py-4">
                                <span v-if="evaluation.passed === true" class="inline-flex items-center gap-1 px-2.5 py-1 bg-green-50 text-green-600 rounded-full text-xs font-medium">
                                    <CheckCircle2 size="12" /> 합격
                                </span>
                                <span v-else-if="evaluation.passed === false" class="inline-flex items-center gap-1 px-2.5 py-1 bg-red-50 text-red-600 rounded-full text-xs font-medium">
                                    <XCircle size="12" /> 불합격
                                </span>
                                <span v-else class="text-gray-400 text-xs">-</span>
                            </td>
                            <td class="px-6 py-4 text-center">
                                <div class="flex items-center justify-center gap-2">
                                    <button @click="openEditModal(evaluation)" class="text-gray-400 hover:text-blue-500 transition">
                                        <Edit size="14" />
                                    </button>
                                    <button @click="deleteEvaluation(evaluation.evaluation_id)" class="text-gray-400 hover:text-red-500 transition">
                                        <Trash2 size="14" />
                                    </button>
                                </div>
                            </td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </div>
      </div>

    </div>

    <!-- Modal (Styled) -->
    <div v-if="showModal" class="fixed inset-0 bg-black/30 backdrop-blur-sm flex items-center justify-center z-50 p-4">
      <div class="bg-white rounded-2xl shadow-xl w-full max-w-md overflow-hidden animate-fade-in-up">
        <div class="px-6 py-4 border-b border-gray-100 flex justify-between items-center bg-gray-50/50">
            <h3 class="font-bold text-gray-800">{{ isEditMode ? '평가 수정' : '평가 추가' }}</h3>
            <button @click="showModal = false" class="text-gray-400 hover:text-gray-600">
                <X size="20" />
            </button>
        </div>
        
        <form @submit.prevent="addEvaluation" class="p-6 space-y-5">
            <div class="space-y-1.5">
                <label class="text-xs font-bold text-gray-500 ml-1">과목</label>
                <input 
                    v-model="newEvaluation.subject" 
                    type="text" 
                    required
                    placeholder="예: Python 기초"
                    class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm" />
            </div>

            <div class="space-y-1.5">
                <label class="text-xs font-bold text-gray-500 ml-1">평가 유형</label>
                <select 
                    v-model="newEvaluation.evaluation_type"
                    required
                    :class="{'text-gray-400': newEvaluation.evaluation_type === ''}"
                    class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm appearance-none">
                    <option disabled value="">평가 유형을 선택해주세요</option>
                    <option>월말 평가</option>
                    <option>과목 평가</option>
                </select>
            </div>

            <div class="space-y-1.5">
                <label class="text-xs font-bold text-gray-500 ml-1">날짜</label>
                <input 
                    v-model="newEvaluation.date" 
                    type="date" 
                    required
                    class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm" />
            </div>

            <div class="grid grid-cols-2 gap-4">
                <div class="space-y-1.5">
                    <label class="text-xs font-bold text-gray-500 ml-1">점수 (선택)</label>
                    <input 
                        v-model.number="newEvaluation.score" 
                        type="number" 
                        min="0"
                        max="100"
                        placeholder="0~100"
                        class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm" />
                </div>
                <div class="space-y-1.5">
                    <label class="text-xs font-bold text-gray-500 ml-1">합격 여부</label>
                    <select 
                        v-model="newEvaluation.passed"
                        class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm appearance-none">
                        <option :value="null">-</option>
                        <option :value="true">합격</option>
                        <option :value="false">불합격</option>
                    </select>
                </div>
            </div>

            <div class="flex gap-3 pt-2">
                <button 
                    type="button"
                    @click="showModal = false"
                    class="evaluation-action-btn cancel">
                    취소
                </button>
                <button 
                    type="submit"
                    class="evaluation-action-btn save">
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

.profile-icon {
    width: 36px;
    height: 36px;
    background-color: #3B82F6;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    margin-top: 4px;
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
.evaluation-add-btn {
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
}

.evaluation-add-btn:hover {
    font-size: 13px;
    font-weight: 800;
}

.evaluation-action-btn {
    flex: 1;
    padding: 12px;
    border-radius: 12px;
    font-size: 14px;
    font-weight: 700;
    transition: all 0.3s ease;
    cursor: pointer;
    border: none;
}

.evaluation-action-btn:hover {
    font-size: 15px;
    font-weight: 800;
}

.evaluation-action-btn.cancel {
    background-color: #f3f4f6;
    color: #4b5563;
}

.evaluation-action-btn.cancel:hover {
    background-color: #e5e7eb;
}

.evaluation-action-btn.save {
    background-color: #3b82f6;
    color: white;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
}

.evaluation-action-btn.save:hover {
    background-color: #2563eb;
    box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
}

</style>
