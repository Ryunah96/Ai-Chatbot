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
import { Edit2, Save, X, Award, KeyRound } from "lucide-vue-next" // UI 아이콘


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

// 비밀번호 변경 관련 상태
const isPasswordChanging = ref(false)
const passwordForm = ref({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const handlePasswordChange = async () => {
    if (!passwordForm.value.oldPassword || !passwordForm.value.newPassword || !passwordForm.value.confirmPassword) {
        alert('모든 필드를 입력해주세요.')
        return
    }

    if (passwordForm.value.newPassword !== passwordForm.value.confirmPassword) {
        alert('새 비밀번호가 일치하지 않습니다.')
        return
    }

    try {
        await api.post('/auth/change-password/', {
            old_password: passwordForm.value.oldPassword,
            new_password: passwordForm.value.newPassword
        })
        
        alert('비밀번호가 성공적으로 변경되었습니다.')
        isPasswordChanging.value = false
        passwordForm.value = { oldPassword: '', newPassword: '', confirmPassword: '' }
    } catch (error: any) {
        console.error(error)
        alert(error.response?.data?.error || '비밀번호 변경에 실패했습니다.')
    }
}

// 컴포넌트 로드시 대시보드 정보 로드
onMounted(() => {
  loadDashboard()
})
</script>

<!-- Template — 마이페이지 UI (ChatBot Style) -->
<template>
  <div class="mypage-wrapper">
    <div class="content-container">
      
      <!-- 상단 헤더 (채팅방 헤더 느낌) -->
      <div class="header-section">
        <h2 class="text-2xl font-bold text-gray-800">마이페이지</h2>
        <p class="text-sm text-gray-400 mt-1">SSAFY Student Profile System</p>
      </div>

      <!-- 1. 칭호 섹션 (시스템 메시지 스타일) -->
      <div class="message-item assistant">
        <div class="profile-icon">
            <Award size="24" class="text-white" />
        </div>
        <div class="message-bubble assistant highlight-bubble">
          <div class="flex flex-col gap-1">
            <span class="text-xs font-bold text-blue-600 mb-1">SYSTEM</span>
            <h3 class="text-lg font-bold text-gray-800">
              현재 칭호: <span class="text-blue-600">{{ title }}</span>
            </h3>
            <p class="text-sm text-gray-600">
              자동 성실 지표 기반 칭호입니다. 오늘도 화이팅하세요! 🎉
            </p>
          </div>
        </div>
      </div>

      <!-- 2. 종합 통계 (어시스턴트 메시지 스타일) -->
      <div v-if="dashboardData" class="message-item assistant">
        <div class="message-bubble assistant w-full">
            <span class="text-xs font-bold text-gray-400 mb-2 block">DASHBOARD</span>
            <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div class="stat-item">
                    <p class="stat-label">총 평가</p>
                    <p class="stat-value text-blue-600">
                        {{ dashboardData.summary?.evaluation_summary?.total_evaluations || 0 }}
                    </p>
                </div>
                <div class="stat-item">
                    <p class="stat-label">합격률</p>
                    <p class="stat-value text-green-600">
                        {{ dashboardData.summary?.evaluation_summary?.pass_rate || 0 }}%
                    </p>
                </div>
                <div class="stat-item">
                    <p class="stat-label">이번달 출석</p>
                    <p class="stat-value text-green-600">
                        {{ dashboardData.summary?.attendance_summary?.출석 || 0 }}
                    </p>
                </div>
                <div class="stat-item">
                    <p class="stat-label">이번달 결석</p>
                    <p class="stat-value text-red-500">
                        {{ dashboardData.summary?.attendance_summary?.결석 || 0 }}
                    </p>
                </div>
            </div>
        </div>
      </div>

      <!-- 3. 개인 정보 (입력 폼 스타일) -->
      <div class="message-item assistant">
        <div class="message-bubble assistant w-full">
            <div class="flex justify-between items-center mb-4">
                <span class="text-xs font-bold text-gray-400">PROFILE INFO</span>
                <button
                    v-if="!isEditing"
                    @click="isPasswordChanging = true"
                    class="text-xs text-[var(--text-muted)] hover:text-[var(--text-body)] font-medium flex items-center gap-1 mr-3"
                >
                    <KeyRound size="14" /> 비밀번호 변경
                </button>
                <button
                    v-if="!isEditing"
                    @click="isEditing = true"
                    class="text-xs text-blue-500 hover:text-blue-700 font-medium flex items-center gap-1"
                >
                    <Edit2 size="14" /> 수정하기
                </button>
            </div>

            <div class="grid grid-cols-1 md:grid-cols-2 gap-x-12 gap-y-28">

                <!-- 학번 (Read Only) -->
                <div class="info-group">
                    <label>학번</label>
                    <div class="read-only-box">
                        {{ currentUser?.student_number || props.userData.studentId }}
                    </div>
                </div>

                <!-- 이름 -->
                <div class="info-group">
                    <label>이름</label>
                    <input
                        v-if="isEditing"
                        v-model="formData.name"
                        type="text"
                        class="edit-input"
                    />
                    <div v-else class="read-only-box">
                        {{ currentUser?.name || props.userData.name }}
                    </div>
                </div>

                <!-- 지역 -->
                <div class="info-group">
                    <label>지역</label>
                    <select
                        v-if="isEditing"
                        v-model="formData.region"
                        class="edit-input"
                    >
                        <option>서울</option>
                        <option>대전</option>
                        <option>광주</option>
                        <option>구미</option>
                        <option>부울경</option>
                    </select>
                    <div v-else class="read-only-box">
                        {{ currentUser?.region || props.userData.region }}
                    </div>
                </div>

                <!-- 반 -->
                <div class="info-group">
                    <label>반</label>
                    <input
                        v-if="isEditing"
                        v-model="formData.class_no"
                        type="text"
                        class="edit-input"
                    />
                    <div v-else class="read-only-box">
                        {{ currentUser?.class_no || props.userData.class }}
                    </div>
                </div>

                <!-- 핸드폰 -->
                <div class="info-group">
                    <label>핸드폰 번호</label>
                    <input
                        v-if="isEditing"
                        v-model="formData.phone"
                        type="tel"
                        class="edit-input"
                    />
                    <div v-else class="read-only-box">
                        {{ currentUser?.phone }}
                    </div>
                </div>

                <!-- 이메일 -->
                <div class="info-group">
                    <label>이메일</label>
                    <input
                        v-if="isEditing"
                        v-model="formData.email"
                        type="email"
                        class="edit-input"
                    />
                    <div v-else class="read-only-box">
                        {{ currentUser?.email }}
                    </div>
                </div>

                <!-- 닉네임 -->
                <div class="info-group">
                    <label>닉네임</label>
                    <input
                        v-if="isEditing"
                        v-model="formData.nickname"
                        type="text"
                        placeholder="닉네임 입력"
                        class="edit-input"
                    />
                    <div v-else class="read-only-box">
                        {{ currentUser?.nickname || '(미설정)' }}
                    </div>
                </div>
            </div>

          
            <!-- 저장/취소 버튼 (수정 모드일 때만 표시) -->
            <div v-if="isEditing" class="flex justify-end gap-2 mt-6 pt-4 border-t border-gray-100">
                <button
                    @click="handleCancel"
                    class="action-btn cancel"
                >
                    <X size="16" /> 취소
                </button>
                <button
                    @click="handleSave"
                    class="action-btn save"
                >
                    <Save size="16" /> 저장
                </button>
            </div>
        </div>
      </div>

      <!-- 비밀번호 변경 모달 -->
      <div v-if="isPasswordChanging" class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
        <div class="bg-white w-full max-w-md rounded-2xl p-6 shadow-2xl transform transition-all">
            <div class="flex justify-between items-center mb-6">
                <h3 class="text-lg font-bold text-gray-800 flex items-center gap-2">
                    <KeyRound size="20" class="text-blue-500"/>
                    비밀번호 변경
                </h3>
                <button @click="isPasswordChanging = false" class="text-gray-400 hover:text-gray-600">
                    <X size="20"/>
                </button>
            </div>

            <div class="space-y-4">
                <div>
                    <label class="block text-sm font-medium text-gray-600 mb-1">현재 비밀번호</label>
                    <input 
                        v-model="passwordForm.oldPassword" 
                        type="password" 
                        placeholder="현재 비밀번호 입력"
                        class="w-full px-4 py-3 rounded-xl border border-gray-200 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 outline-none transition-all"
                    />
                </div>
                <div>
                    <label class="block text-sm font-medium text-gray-600 mb-1">새 비밀번호</label>
                    <input 
                        v-model="passwordForm.newPassword" 
                        type="password" 
                        placeholder="새 비밀번호 입력"
                        class="w-full px-4 py-3 rounded-xl border border-gray-200 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 outline-none transition-all"
                    />
                </div>
                <div>
                    <label class="block text-sm font-medium text-gray-600 mb-1">새 비밀번호 확인</label>
                    <input 
                        v-model="passwordForm.confirmPassword" 
                        type="password" 
                        placeholder="새 비밀번호 다시 입력"
                        class="w-full px-4 py-3 rounded-xl border border-gray-200 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 outline-none transition-all"
                    />
                </div>
            </div>

            <div class="flex gap-3 mt-8 pb-2">
                <button 
                    @click="isPasswordChanging = false" 
                    class="flex-1 py-3 rounded-xl bg-gray-100 text-gray-600 font-medium hover:bg-gray-200 transition-colors"
                >
                    취소
                </button>
                <button 
                    @click="handlePasswordChange" 
                    class="flex-1 py-3 rounded-xl btn-primary text-white font-medium hover:bg-blue-700 transition-colors shadow-lg shadow-blue-200"
                >
                    변경하기
                </button>
            </div>
        </div>
      </div>

    </div>
  </div>
</template>

<style scoped>
/* 전체 래퍼: 챗봇 배경색과 동일하게 */
.mypage-wrapper {
  width: 100%;
  min-height: 100%;
  background-color: white;
  display: flex;
  justify-content: center;
  padding-top: 2rem;
  padding-bottom: 4rem;
}

/* 컨텐츠 컨테이너: 챗봇 메시지 영역 너비와 유사하게 */
.content-container {
  width: 100%;
  max-width: 850px;
  padding: 0 1rem;
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

/* 헤더 섹션 */
.header-section {
  text-align: center;
  margin-bottom: 1rem;
}

/* 메시지 아이템 공통 */
.message-item {
  display: flex;
  width: 100%;
  gap: 12px;
}

.message-item.assistant {
  justify-content: flex-start;
}

/* 프로필 아이콘 (시스템 메시지용) */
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

/* 말풍선 스타일 */
.message-bubble {
  padding: 20px 24px;
  border-radius: 20px;
  border-bottom-left-radius: 4px; /* 챗봇 스타일 */
  font-size: 15px;
  line-height: 1.6;
  box-shadow: 0 4px 10px -2px rgba(0, 0, 0, 0.05);
  background-color: #F3F4F6;
  color: #1F2937;
  border: 1px solid #E5E7EB;
}

/* 강조 말풍선 (칭호) */
.highlight-bubble {
  background-color: #EFF6FF; /* 아주 연한 블루 */
  border-color: #DBEAFE;
}

/* 통계 아이템 */
.stat-item {
    background-color: white;
    padding: 12px;
    border-radius: 12px;
    text-align: center;
    border: 1px solid #E5E7EB;
}

.stat-label {
    font-size: 12px;
    color: #6B7280;
    margin-bottom: 4px;
}

.stat-value {
    font-size: 18px;
    font-weight: 700;
}

/* 정보 그룹 */
.info-group {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.info-group label {
    font-size: 13px;
    color: #6B7280;
    font-weight: 500;
    margin-left: 4px;
    
}

/* 읽기 전용 박스 */
.read-only-box {
    padding: 16px 20px;
    background-color: white;
    border-radius: 16px;
    color: #374151;
    font-weight: 500;
    border: 1px solid #E5E7EB; /* Add border like dashboard */
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05); /* Subtle shadow */
    margin-bottom: 12px;
}

/* 수정 입력창 (챗봇 입력창 스타일) */
.edit-input {
    width: 100%;
    padding: 16px 20px;
    background-color: white;
    border: 1px solid #E5E7EB;
    border-radius: 16px;
    color: #1F2937;
    font-size: 15px;
    outline: none;
    transition: all 0.2s;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}

.edit-input:focus {
    border-color: #3B82F6;
    box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.1);
}

/* 버튼 스타일 */
.action-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 8px 16px;
    border-radius: 20px;
    font-size: 14px;
    font-weight: 500;
    transition: all 0.2s;
}

.action-btn.save {
    background-color: #3B82F6;
    color: white;
}

.action-btn.save:hover {
    background-color: #2563EB;
}

.action-btn.cancel {
    background-color: #E5E7EB;
    color: #4B5563;
}

.action-btn.cancel:hover {
    background-color: #D1D5DB;
}
</style>
