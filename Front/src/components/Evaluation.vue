<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useAuth } from '../stores/auth'
import api from '../api'
import { Target, TrendingUp, Award, XCircle, CheckCircle2, Plus, X, Edit, Trash2 } from "lucide-vue-next"

const props = defineProps<{
  userData: any
}>()

const { currentUser } = useAuth()

const evaluations = ref([])
const loading = ref(false)
const showModal = ref(false)
const isEditMode = ref(false)
const editingId = ref(null)
const newEvaluation = ref({
  subject: '',
  evaluation_type: '프로젝트',
  date: new Date().toISOString().split('T')[0],
  score: null as number | null,
  passed: null as boolean | null
})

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

const openCreateModal = () => {
  isEditMode.value = false
  editingId.value = null
  newEvaluation.value = {
    subject: '',
    evaluation_type: '프로젝트',
    date: new Date().toISOString().split('T')[0],
    score: null,
    passed: null
  }
  showModal.value = true
}

const addEvaluation = async () => {
  if (!currentUser.value?.student_id) return
  
  try {
    if (isEditMode.value && editingId.value) {
      // Update existing evaluation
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
      // Create new evaluation
      await api.post(`/students/${currentUser.value.student_id}/evaluations/`, {
        subject: newEvaluation.value.subject,
        evaluation_type: newEvaluation.value.evaluation_type,
        date: newEvaluation.value.date,
        score: newEvaluation.value.score,
        passed: newEvaluation.value.passed
      })
      alert('평가가 추가되었습니다!')
    }
    
    showModal.value = false
    newEvaluation.value = {
      subject: '',
      evaluation_type: '프로젝트',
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

const passedCount = computed(() => evaluations.value.filter((e: any) => e.passed === true).length)
const failedCount = computed(() => evaluations.value.filter((e: any) => e.passed === false).length)
const passRate = computed(() => {
  const total = evaluations.value.length
  return total > 0 ? Math.round((passedCount.value / total) * 100) : 0
})

onMounted(() => {
  loadEvaluations()
})
</script>

<template>
  <div class="max-w-6xl mx-auto pb-10">
    <div class="flex items-center justify-between mb-6">
      <h2 class="text-2xl text-gray-800">평가 결과</h2>
      <button 
        @click="openCreateModal"
        class="flex items-center gap-2 px-4 py-2 bg-[#3396F4] text-white rounded-lg hover:bg-[#1976D2] transition">
        <Plus size="18" />
        평가 추가
      </button>
    </div>

    <!-- Summary Cards -->
    <div class="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
      <div class="bg-white rounded-xl shadow-md px-4 py-4">
        <div class="flex items-center justify-between mb-2">
          <p class="text-gray-500 text-sm">전체 평가</p>
          <Target size="22" class="text-[#3396F4]" />
        </div>
        <p class="text-3xl font-semibold">{{ evaluations.length }}</p>
      </div>

      <div class="bg-white rounded-xl shadow-md px-4 py-4">
        <div class="flex items-center justify-between mb-2">
          <p class="text-gray-500 text-sm">합격률</p>
          <TrendingUp size="22" class="text-green-500" />
        </div>
        <p class="text-3xl font-semibold">{{ passRate }}%</p>
      </div>

      <div class="bg-white rounded-xl shadow-md px-4 py-4">
        <div class="flex items-center justify-between mb-2">
          <p class="text-gray-500 text-sm">합격</p>
          <CheckCircle2 size="22" class="text-green-500" />
        </div>
        <p class="text-3xl font-semibold">{{ passedCount }}</p>
      </div>

      <div class="bg-white rounded-xl shadow-md px-4 py-4">
        <div class="flex items-center justify-between mb-2">
          <p class="text-gray-500 text-sm">불합격</p>
          <XCircle size="22" class="text-red-500" />
        </div>
        <p class="text-3xl font-semibold">{{ failedCount }}</p>
      </div>
    </div>

    <!-- Table -->
    <div class="bg-white rounded-xl shadow-lg overflow-hidden">
      <div v-if="loading" class="p-8 text-center text-gray-500">
        Loading...
      </div>
      <div v-else-if="evaluations.length === 0" class="p-8 text-center text-gray-500">
        평가 기록이 없습니다
      </div>
      <table v-else class="w-full text-sm">
        <thead class="bg-gray-50 border-b">
          <tr>
            <th class="px-6 py-3 text-left text-gray-600">날짜</th>
            <th class="px-6 py-3 text-left text-gray-600">과목</th>
            <th class="px-6 py-3 text-left text-gray-600">유형</th>
            <th class="px-6 py-3 text-left text-gray-600">점수</th>
            <th class="px-6 py-3 text-left text-gray-600">합격 여부</th>
            <th class="px-6 py-3 text-center text-gray-600">관리</th>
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
              class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]" />
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">평가 유형</label>
            <select 
              v-model="newEvaluation.evaluation_type"
              class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]">
              <option>프로젝트</option>
              <option>시험</option>
              <option>과제</option>
              <option>발표</option>
            </select>
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">날짜</label>
            <input 
              v-model="newEvaluation.date" 
              type="date" 
              required
              class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]" />
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">점수 (선택)</label>
            <input 
              v-model.number="newEvaluation.score" 
              type="number" 
              min="0"
              max="100"
              placeholder="0-100"
              class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]" />
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">합격 여부</label>
            <select 
              v-model="newEvaluation.passed"
              class="w-full px-3 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]">
              <option :value="null">-</option>
              <option :value="true">합격</option>
              <option :value="false">불합격</option>
            </select>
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
  </div>
</template>
