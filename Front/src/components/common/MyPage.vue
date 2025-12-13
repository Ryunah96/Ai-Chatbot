<!-- // ---------------------------------------------------------
//
// 📌 MyPage.vue — SSAFY 학생 마이페이지 컴포넌트
//
// 기능 요약:
// - 로그인한 학생의 정보를 조회하고 수정할 수 있는 페이지
// - 자동 칭호 계산 기능 (출결/알고리즘 데이터 기반)
// - API에서 대시보드 요약 데이터를 불러와 종합 통계 표시
// - 이름/지역/반/연락처/이메일/닉네임 등 개인정보 수정 가능
// - 수정모드 / 조회모드 전환 (isEditing)
// - 저장(PATCH) 및 취소 기능 제공
//
// --------------------------------------------------------- -->

<script setup lang="ts">
import { ref, computed, onMounted } from "vue"
import { useAuth } from '../../stores/auth' // Pinia Store — 현재 로그인 학생 정보 사용
import api from '../../api' // Axios Wrapper — 백엔드 API 요청
import { Edit2, Save, X, Award } from "lucide-vue-next" // UI 아이콘


// Props — 부모(MainLayout 또는 App.vue)에서 전달되는 사용자 기본 정보 -> (현재는 currentUser로 overwrite되므로 fallback용으로 사용됨)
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

// Pinia Auth Store — 로그인한 사용자 정보 접근
const { currentUser } = useAuth()

// 개인정보 수정 모드 여부
const isEditing = ref(false)

// formData — input v-model로 바운딩되는 데이터 (수정 시 사용) -> 초기값은 currentUser 기준으로 설정
const formData = ref({
  name: currentUser.value?.name || '',
  region: currentUser.value?.region || '',
  class_no: currentUser.value?.class_no || '',
  phone: currentUser.value?.phone || '',
  email: currentUser.value?.email || '',
  nickname: currentUser.value?.nickname || ''
})

// 대시보드 정보 (출결/알고리즘/평가 요약 데이터)
const dashboardData = ref<any>(null)
const loading = ref(false)

// 🔥 자동 칭호 계산 로직 -> 대시보드 출석/알고리즘 활동 기반 칭호 자동 생성
const title = computed(() => {
  if (!dashboardData.value) return '칭호 준비중...'

  const attendance = dashboardData.value.summary.attendance_summary
  const algorithm = dashboardData.value.summary.algorithm_summary
  
  const monthlyAbsent = attendance?.결석 || 0
  const lateOrEarlyLeave = (attendance?.지각 || 0) + (attendance?.조퇴 || 0)

  const algoWeekly = algorithm?.weekly_solve_count || 0
  const algoDaily = algorithm?.daily_solve_count || 0

  // 출석 기반 칭호
  if (monthlyAbsent === 0 && lateOrEarlyLeave === 0) {
    return '이정도면 집이 싸피!'
  } else if (lateOrEarlyLeave <= 2) {
    return '성실한 교육생'
  } else if (monthlyAbsent >= 1) {
    return '출석 위험 주의!'
  }

  // 알고리즘 기반 칭호
  if (algoDaily >= 30) {
    return '알고리즘 철인'
  } else if (algoWeekly >= 3) {
    return '성장형 개발자'
  }

  return '열심히 준비 중!'
})

// loadDashboard() -> 로그인한 학생의 대시보드 요약 데이터 API 요청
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

// 수정된 개인정보를 서버로 PATCH 요청 → 저장 후 UI 업데이트
const handleSave = async () => {
  if (!currentUser.value?.student_id) return
  
  try {
    const response = await api.patch(`/students/${currentUser.value.student_id}/`, formData.value)
    
    // currentUser 정보 갱신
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

// 수정 취소 → 원래 값 다시 세팅 + 수정모드 종료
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

// 컴포넌트 로드시 대시보드 정보 로드
onMounted(() => {
  loadDashboard()
})
</script>

<!-- Template — 마이페이지 UI -->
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


    <!-- 🔹 대시보드 요약 정보 -->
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
