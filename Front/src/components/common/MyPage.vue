<script setup lang="ts">
import { ref, computed, onMounted } from "vue"
import { useAuth } from '../../stores/auth'
import api from '../../api'
import { Edit2, Save, X, Award } from "lucide-vue-next"

const props = defineProps<{
  userData: {
    studentId: string | number
    name: string
    region: string
    class: string
    title: string
    titleRank: number
  }
}>()

const { currentUser } = useAuth()

const isEditing = ref(false)
const formData = ref({
  name: currentUser.value?.name || '',
  region: currentUser.value?.region || '',
  class_no: currentUser.value?.class_no || '',
  phone: currentUser.value?.phone || '',
  email: currentUser.value?.email || '',
  nickname: currentUser.value?.nickname || ''
})

const dashboardData = ref<any>(null)
const loading = ref(false)

// 🔥 자동 칭호 계산 로직
const title = computed(() => {
  if (!dashboardData.value) return '칭호 준비중...'

  const attendance = dashboardData.value.summary.attendance_summary
  const algorithm = dashboardData.value.summary.algorithm_summary
  
  const monthlyAbsent = attendance?.결석 || 0
  const lateOrEarlyLeave = (attendance?.지각 || 0) + (attendance?.조퇴 || 0)

  const algoWeekly = algorithm?.weekly_solve_count || 0
  const algoDaily = algorithm?.daily_solve_count || 0

  // 출석 관련
  if (monthlyAbsent === 0 && lateOrEarlyLeave === 0) {
    return '이정도면 집이 싸피!'
  } else if (lateOrEarlyLeave <= 2) {
    return '성실한 교육생'
  } else if (monthlyAbsent >= 1) {
    return '출석 위험 주의!'
  }

  // 알고리즘
  if (algoDaily >= 30) {
    return '알고리즘 철인'
  } else if (algoWeekly >= 3) {
    return '성장형 개발자'
  }

  return '열심히 준비 중!'
})

const loadDashboard = async () => {
  if (!currentUser.value?.student_id) return
  
  loading.value = true
  try {
    const response = await api.get(`/students/${currentUser.value.student_id}/dashboard/`)
    dashboardData.value = response.data
  } catch (error) {
    console.error('Failed to load dashboard:', error)
  } finally {
    loading.value = false
  }
}

const handleSave = async () => {
  if (!currentUser.value?.student_id) return
  
  try {
    const response = await api.patch(`/students/${currentUser.value.student_id}/`, formData.value)
    
    // Update currentUser with new data
    currentUser.value = response.data
    localStorage.setItem('currentUser', JSON.stringify(response.data))
    
    alert('정보가 업데이트되었습니다!')
    await loadDashboard()
    isEditing.value = false
  } catch (error) {
    console.error('Failed to update profile:', error)
    alert('업데이트 실패')
  }
}

const handleCancel = () => {
  formData.value = {
    name: currentUser.value?.name || '',
    region: currentUser.value?.region || '',
    class_no: currentUser.value?.class_no || '',
    phone: currentUser.value?.phone || '',
    email: currentUser.value?.email || '',
    nickname: currentUser.value?.nickname || ''
  }
  isEditing.value = false
}

onMounted(() => {
  loadDashboard()
})
</script>

<template>
  <div class="max-w-5xl mx-auto pb-16 px-4">
    <!-- 상단 제목 + 수정 버튼 -->
    <div class="flex items-center justify-between mb-6">
      <h2 class="text-2xl text-gray-800 font-bold">마이페이지</h2>

      <button
        v-if="!isEditing"
        @click="isEditing = true"
        class="flex items-center gap-2 px-4 py-2 bg-[#3396F4] text-white rounded-lg hover:bg-[#1976D2] transition"
      >
        <Edit2 size="18" />
        정보 수정
      </button>
    </div>

    <!-- 칭호 카드 -->
    <div
      class="relative rounded-xl shadow-xl p-8 mb-10
            bg-gradient-to-r from-sky-400 via-blue-500 to-blue-600">

      <div class="flex items-center gap-3 mb-3 relative z-10">
        <Award size="32" class="shadow-sm text-black" />
        <h3 class="text-xl font-bold drop-shadow-md text-black">
          내 칭호
        </h3>
      </div>

      <!-- 🔥 자동 칭호 출력 -->
      <p class="relative z-10 text-4xl font-extrabold leading-tight text-gray-800">
        {{ title }}
      </p>

      <p class="relative z-10 mt-2 text-lg font-medium text-gray-500">
        자동 성실 지표 기반 칭호 🎉
      </p>
    </div>




    <!-- 대시보드 Summary -->
    <div v-if="dashboardData" class="bg-white rounded-xl shadow-lg p-6 mb-8">
      <h3 class="text-lg text-gray-800 font-semibold mb-4">종합 통계</h3>
      <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div class="text-center">
          <p class="text-gray-500 text-sm">총 평가</p>
          <p class="text-2xl font-semibold text-[#3396F4]">
            {{ dashboardData.summary?.evaluation_summary?.total_evaluations || 0 }}
          </p>
        </div>
        <div class="text-center">
          <p class="text-gray-500 text-sm">합격률</p>
          <p class="text-2xl font-semibold text-green-600">
            {{ dashboardData.summary?.evaluation_summary?.pass_rate || 0 }}%
          </p>
        </div>
        <div class="text-center">
          <p class="text-gray-500 text-sm">이번달 출석</p>
          <p class="text-2xl font-semibold text-green-600">
            {{ dashboardData.summary?.attendance_summary?.출석 || 0 }}
          </p>
        </div>
        <div class="text-center">
          <p class="text-gray-500 text-sm">이번달 결석</p>
          <p class="text-2xl font-semibold text-red-600">
            {{ dashboardData.summary?.attendance_summary?.결석 || 0 }}
          </p>
        </div>
      </div>
    </div>

    <!-- 개인 정보 카드 -->
    <div class="bg-white rounded-xl shadow-lg p-8">
      <h3 class="text-lg text-gray-800 font-semibold mb-6">개인 정보</h3>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">

        <!-- 학번 -->
        <div>
          <label class="text-sm font-medium text-gray-600">학번</label>
          <p class="mt-2 text-gray-800 bg-gray-50 px-4 py-2 rounded-lg">{{ currentUser?.student_number || props.userData.studentId }}</p>
        </div>

        <!-- 이름 -->
        <div>
          <label class="text-sm font-medium text-gray-600">이름</label>
          <input
            v-if="isEditing"
            v-model="formData.name"
            type="text"
            class="w-full mt-2 px-4 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]"
          />
          <p v-else class="mt-2 text-gray-800 bg-gray-50 px-4 py-2 rounded-lg">{{ currentUser?.name || props.userData.name }}</p>
        </div>

        <!-- 지역 -->
        <div>
          <label class="text-sm font-medium text-gray-600">지역</label>
          <select
            v-if="isEditing"
            v-model="formData.region"
            class="w-full mt-2 px-4 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]"
          >
            <option>서울</option>
            <option>대전</option>
            <option>광주</option>
            <option>구미</option>
            <option>부울경</option>
          </select>
          <p v-else class="mt-2 text-gray-800 bg-gray-50 px-4 py-2 rounded-lg">{{ currentUser?.region || props.userData.region }}</p>
        </div>

        <!-- 반 -->
        <div>
          <label class="text-sm font-medium text-gray-600">반</label>
          <input
            v-if="isEditing"
            v-model="formData.class_no"
            type="text"
            class="w-full mt-2 px-4 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]"
          />
          <p v-else class="mt-2 text-gray-800 bg-gray-50 px-4 py-2 rounded-lg">{{ currentUser?.class_no || props.userData.class }}</p>
        </div>

        <!-- 핸드폰 번호 -->
        <div>
          <label class="text-sm font-medium text-gray-600">핸드폰 번호</label>
          <input
            v-if="isEditing"
            v-model="formData.phone"
            type="tel"
            class="w-full mt-2 px-4 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]"
          />
          <p v-else class="mt-2 text-gray-800 bg-gray-50 px-4 py-2 rounded-lg">{{ currentUser?.phone }}</p>
        </div>

        <!-- 이메일 -->
        <div>
          <label class="text-sm font-medium text-gray-600">이메일</label>
          <input
            v-if="isEditing"
            v-model="formData.email"
            type="email"
            class="w-full mt-2 px-4 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]"
          />
          <p v-else class="mt-2 text-gray-800 bg-gray-50 px-4 py-2 rounded-lg">{{ currentUser?.email }}</p>
        </div>

        <!-- 닉네임 -->
        <div>
          <label class="text-sm font-medium text-gray-600">닉네임 (게시판용)</label>
          <input
            v-if="isEditing"
            v-model="formData.nickname"
            type="text"
            placeholder="닉네임을 입력하세요"
            class="w-full mt-2 px-4 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]"
          />
          <p v-else class="mt-2 text-gray-800 bg-gray-50 px-4 py-2 rounded-lg">
            {{ currentUser?.nickname || '(설정 안 됨)' }}
          </p>
        </div>
      </div>

      <!-- 버튼 영역 -->
      <div v-if="isEditing" class="flex gap-3 mt-6">
        <button
          @click="handleSave"
          class="flex items-center gap-2 px-4 py-2 bg-[#3396F4] text-white rounded-lg hover:bg-[#1976D2] transition"
        >
          <Save size="18" /> 저장
        </button>

        <button
          @click="handleCancel"
          class="flex items-center gap-2 px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition"
        >
          <X size="18" /> 취소
        </button>
      </div>
    </div>
  </div>
</template>
