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
import { useAuth } from '../../stores/auth'
import api from '../../api'
import { Edit2, Save, X, Award, KeyRound } from "lucide-vue-next"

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

// 닉네임 중복 확인 관련 상태
const isNicknameChecked = ref(true) // 초기값은 본인 닉네임이므로 true
const nicknameMessage = ref('')
const isNicknameAvailable = ref(true)

// 닉네임이 변경되면 중복 확인 상태 초기화
const handleNicknameChange = () => {
  if (formData.value.nickname === currentUser.value?.nickname) {
    isNicknameChecked.value = true
    nicknameMessage.value = ''
    isNicknameAvailable.value = true
  } else {
    isNicknameChecked.value = false
    nicknameMessage.value = ''
    isNicknameAvailable.value = false
  }
}

// 닉네임 중복 확인
const checkNickname = async () => {
    if (!formData.value.nickname) {
        alert('닉네임을 입력해주세요.')
        return
    }

    // 본인 닉네임이면 통과
    if (formData.value.nickname === currentUser.value?.nickname) {
        isNicknameChecked.value = true
        isNicknameAvailable.value = true
        nicknameMessage.value = '현재 사용 중인 닉네임입니다.'
        return
    }

    try {
        const response = await api.post('/auth/check-nickname/', {
            nickname: formData.value.nickname
        })

        if (response.data.available) {
            isNicknameChecked.value = true
            isNicknameAvailable.value = true
            nicknameMessage.value = '사용 가능한 닉네임입니다.'
        } else {
            isNicknameChecked.value = true
            isNicknameAvailable.value = false
            nicknameMessage.value = '이미 사용 중인 닉네임입니다.'
        }
    } catch (error) {
        console.error(error)
        alert('중복 확인 중 오류가 발생했습니다.')
    }
}

const dashboardData = ref<any>(null)
const loading = ref(false)

const titleStats = computed(() => {
  if (!dashboardData.value) return { attendanceRate: 0, subjectPass: 0, monthlyPass: 0, streak: 0 }

  const summary = dashboardData.value.summary || {}
  const attendance = summary.attendance_summary || {}
  const evaluations = dashboardData.value.evaluations || []
  const algorithms = dashboardData.value.algorithm_records || []

  // 1. 출석률 계산 (출석 / (출석 + 지각 + 조퇴 + 결석))
  // 보통 싸피는 지각/조퇴 3회 = 결석 1회지만, 여기서는 단순 비율로 계산하거나 
  // 백엔드 의도에 맞춰 '출석' 상태만 인정하는 방식으로 계산
  const totalAttend = (attendance['출석'] || 0) + (attendance['지각'] || 0) + (attendance['조퇴'] || 0) + (attendance['결석'] || 0)
  const attendanceRate = totalAttend > 0 ? ((attendance['출석'] || 0) / totalAttend) * 100 : 0

  // 2. 평가 통과 횟수 (과목평가, 월말평가 구분)
  const subjectPass = evaluations.filter((e: any) => e.evaluation_type?.replace(/\s/g, '') === '과목평가' && e.passed).length
  const monthlyPass = evaluations.filter((e: any) => e.evaluation_type?.replace(/\s/g, '') === '월말평가' && e.passed).length

  // 3. 알고리즘 스트릭 계산
  let streak = 0
  if (algorithms.length > 0) {
    const solvedDates = [...new Set(
      algorithms.map((a: any) => a.uploaded_at.split('T')[0])
    )].sort((a, b) => new Date(b).getTime() - new Date(a).getTime())

    streak = 1
    let currentDate = new Date(solvedDates[0])

    for (let i = 1; i < solvedDates.length; i++) {
      const prevDate = new Date(solvedDates[i])
      const diffDays = Math.round((currentDate.getTime() - prevDate.getTime()) / (1000 * 60 * 60 * 24))

      if (diffDays === 1) {
        streak++
        currentDate = prevDate
      } else {
        break
      }
    }
  }

  return { attendanceRate, subjectPass, monthlyPass, streak }
})

const title = computed(() => {
  if (!dashboardData.value) return '칭호 준비중...'

  const { attendanceRate, subjectPass, monthlyPass, streak } = titleStats.value

  /* =========================
   * 1️⃣ 출결 관련 칭호 (최우선)
   * ========================= */
  if (attendanceRate >= 90 && attendanceRate <= 100) {
    return '이정도면 집이 싸피!🏠'
  }
  if (attendanceRate >= 70 && attendanceRate <= 89) {
    return '출석 괜찮...아요?⏰'
  }
  if (attendanceRate >= 40 && attendanceRate <= 69) {
    return '수동 싸탈 위기!!⚠️'
  }

  /* =========================
   * 2️⃣ 평가 관련 칭호
   * ========================= */
  if ((subjectPass >= 6) || (monthlyPass >= 3)) {
    return '시험이 제일 쉬웠어요 🎉'
  }
  if ((subjectPass >= 4) || (monthlyPass === 2)) {
    return '곧 싸탈 걱정 끝!👊'
  }
  if ((subjectPass >= 1) || (monthlyPass === 1)) {
    return 'PASS 맛을 본 개발자⭐️'
  }

  /* =========================
   * 3️⃣ 알고리즘 관련 칭호
   * ========================= */
  if (streak >= 30) return '1일 1알고리즘 고수 등극👑'
  if (streak >= 14) return '1일 1알고리즘 중수 등극🔱'
  if (streak >= 7) return '1일 1알고리즘 초보자 등극🔰'
  if (streak >= 1) return '1일 1알고리즘 희망러 등극🪽'

  return '칭호가 아직 없어요...💸'
})

// 선택된 칭호 (로컬 스토리지에 저장)
const selectedTitle = ref(localStorage.getItem('selectedTitle') || '')

// 칭호 목록 표시 여부
const showTitleList = ref(false)

// 모든 칭호 목록 정의
const allTitles = [
  // 출결 관련
  { id: 'attendance_100', name: '이정도면 집이 싸피!🏠', category: '출결', condition: () => titleStats.value.attendanceRate >= 90 },
  { id: 'attendance_70', name: '출석 괜찮...아요?⏰', category: '출결', condition: () => titleStats.value.attendanceRate >= 70 && titleStats.value.attendanceRate < 90 },
  { id: 'attendance_40', name: '수동 싸탈 위기!!⚠️', category: '출결', condition: () => titleStats.value.attendanceRate >= 40 && titleStats.value.attendanceRate < 70 },
  
  // 평가 관련
  { id: 'eval_high', name: '시험이 제일 쉬웠어요 🎉', category: '평가', condition: () => titleStats.value.subjectPass >= 6 || titleStats.value.monthlyPass >= 3 },
  { id: 'eval_mid', name: '곧 싸탈 걱정 끝!👊', category: '평가', condition: () => titleStats.value.subjectPass >= 4 || titleStats.value.monthlyPass === 2 },
  { id: 'eval_low', name: 'PASS 맛을 본 개발자⭐️', category: '평가', condition: () => titleStats.value.subjectPass >= 1 || titleStats.value.monthlyPass === 1 },
  
  // 알고리즘 관련
  { id: 'algo_master', name: '1일 1알고리즘 고수 등극👑', category: '알고리즘', condition: () => titleStats.value.streak >= 30 },
  { id: 'algo_advanced', name: '1일 1알고리즘 중수 등극🔱', category: '알고리즘', condition: () => titleStats.value.streak >= 14 },
  { id: 'algo_beginner', name: '1일 1알고리즘 초보자 등극🔰', category: '알고리즘', condition: () => titleStats.value.streak >= 7 },
  { id: 'algo_starter', name: '1일 1알고리즘 희망러 등극🪽', category: '알고리즘', condition: () => titleStats.value.streak >= 1 },
]

// 획득한 칭호 목록
const earnedTitles = computed(() => {
  return allTitles.filter(t => t.condition())
})

// 표시할 칭호 (선택된 칭호가 있으면 그것을, 없으면 기본 칭호)
const displayTitle = computed(() => {
  if (selectedTitle.value && earnedTitles.value.find(t => t.name === selectedTitle.value)) {
    return selectedTitle.value
  }
  return title.value
})

// 칭호 선택
const selectTitle = (titleName: string) => {
  selectedTitle.value = titleName
  localStorage.setItem('selectedTitle', titleName)
}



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
  
  // 닉네임 중복 확인 여부 체크
  if (formData.value.nickname !== currentUser.value?.nickname && (!isNicknameChecked.value || !isNicknameAvailable.value)) {
    alert('닉네임 중복 확인이 필요합니다.')
    return
  }

  try {
    const response = await api.patch(`/students/${currentUser.value.student_id}/`, formData.value)
    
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

onMounted(() => {
  loadDashboard()
})
</script>

<template>
  <div class="mypage-wrapper">
    <div class="content-container">
      
      <!-- 상단 헤더 -->
      <div class="header-section">
        <h2 class="text-2xl font-bold text-gray-800">마이페이지</h2>
        <p class="text-sm text-gray-400 mt-1">SSAFY Student Profile System</p>
      </div>

      <!-- 1. 칭호 섹션 -->
      <div class="message-item assistant">
        <div class="profile-icon">
            <Award size="24" class="text-white" />
        </div>
        <div class="message-bubble assistant highlight-bubble w-full">
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <!-- 현재 칭호 표시 -->
            <div class="flex flex-col gap-1">
              <span class="text-xs font-bold text-blue-600 mb-1">SYSTEM</span>
              <h3 class="text-lg font-bold text-gray-800">
                현재 칭호: <span class="text-blue-600">{{ displayTitle }}</span>
              </h3>
              <p class="text-sm text-gray-600">
                오늘도 화이팅하세요! 🎉
              </p>
            </div>

            <!-- 칭호 선택 박스 -->
            <div class="flex flex-col gap-2">
              <button
                @click="showTitleList = !showTitleList"
                class="title-toggle-btn"
              >
                <span class="text-sm font-bold">{{ showTitleList ? '칭호 목록 닫기' : '획득한 칭호 보기' }}</span>
                <span class="text-sm text-blue-500">{{ earnedTitles.length }}개</span>
              </button>
              
              <div v-if="showTitleList" class="bg-white rounded-xl p-3 border border-gray-200 max-h-[200px] overflow-y-auto custom-scrollbar animate-fade-in">
                <div class="space-y-2">
                  <div
                    v-for="titleItem in allTitles"
                    :key="titleItem.id"
                    @click="earnedTitles.find(t => t.id === titleItem.id) ? selectTitle(titleItem.name) : null"
                    class="px-3 py-2 rounded-lg text-sm font-medium transition-all cursor-pointer"
                    :class="[
                      earnedTitles.find(t => t.id === titleItem.id)
                        ? 'bg-blue-50 text-blue-700 hover:bg-blue-100 border border-blue-200'
                        : 'bg-gray-100 text-gray-400 cursor-not-allowed border border-gray-200',
                      selectedTitle === titleItem.name ? 'ring-2 ring-blue-500' : ''
                    ]"
                  >
                    <div class="flex items-center justify-between">
                      <span>{{ titleItem.name }}</span>
                      <span class="text-xs opacity-60">[{{ titleItem.category }}]</span>
                    </div>
                  </div>
                  <div v-if="allTitles.length === 0" class="text-center py-4 text-gray-400 text-sm">
                    칭호가 없습니다
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 2. 종합 통계 -->
      <div v-if="dashboardData" class="message-item assistant">
        <div class="message-bubble assistant w-full">
            <span class="text-xs font-bold text-gray-400 mb-2 block">MYPAGE DASHBOARD</span>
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

      <!-- 3. 개인 정보 -->
      <div class="message-item assistant">
        <div class="message-bubble assistant w-full">
            <div class="flex justify-between items-center mb-6">
                <span class="text-xs font-bold text-gray-400">PROFILE INFO</span>
                <button
                    v-if="!isEditing"
                    @click="isEditing = true"
                    class="edit-profile-btn"
                >
                    <Edit2 size="14" /> 수정하기
                </button>
            </div>

            <div class="info-grid">

                <!-- 학번 -->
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
                    <div v-if="isEditing" class="flex flex-col gap-2">
                        <div class="flex gap-2">
                            <input
                                v-model="formData.nickname"
                                type="text"
                                placeholder="닉네임 입력"
                                class="edit-input flex-1"
                                @input="handleNicknameChange"
                            />
                            <button 
                                @click="checkNickname"
                                class="px-4 py-2 bg-gray-100 text-gray-600 rounded-full text-xs font-bold hover:bg-gray-200 transition-colors whitespace-nowrap border border-gray-200"
                                :class="{'bg-blue-50 text-blue-600 border-blue-200': isNicknameChecked && isNicknameAvailable, 'bg-red-50 text-red-600 border-red-200': isNicknameChecked && !isNicknameAvailable}"
                            >
                                중복확인
                            </button>
                        </div>
                        <p v-if="nicknameMessage" class="text-xs" :class="isNicknameAvailable ? 'text-blue-500' : 'text-red-500'">
                            {{ nicknameMessage }}
                        </p>
                    </div>
                    <div v-else class="read-only-box">
                        {{ currentUser?.nickname || '(미설정)' }}
                    </div>
                </div>
            </div>

            <!-- 저장/취소 버튼 -->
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

            <!-- 비밀번호 변경 버튼 -->
            <div v-if="!isEditing" class="mt-6 pt-4 border-t border-gray-100">
                <button
                    @click="isPasswordChanging = true"
                    class="password-change-btn"
                >
                    <KeyRound size="16" /> 비밀번호 변경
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
/* 전체 래퍼 */
.mypage-wrapper {
  width: 100%;
  min-height: 100%;
  background-color: white;
  display: flex;
  justify-content: center;
  padding-top: 2rem;
  padding-bottom: 4rem;
}

/* 컨텐츠 컨테이너 */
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

/* 메시지 아이템 */
.message-item {
  display: flex;
  width: 100%;
  gap: 12px;
}

.message-item.assistant {
  justify-content: flex-start;
}

/* 프로필 아이콘 */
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

/* 말풍선 */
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

/* 강조 말풍선 */
.highlight-bubble {
  background-color: #EFF6FF;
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

/* 정보 그리드 */
.info-grid {
    display: grid;
    grid-template-columns: 1fr;
    gap: 1.25rem 2rem;
}

@media (min-width: 768px) {
    .info-grid {
        grid-template-columns: repeat(2, 1fr);
    }
}

/* 정보 그룹 */
.info-group {
    display: flex;
    flex-direction: column;
    gap: 8px;
}

.info-group label {
    font-size: 13px;
    color: #6B7280;
    font-weight: 600;
    margin-left: 4px;
}

/* 읽기 전용 박스 */
.read-only-box {
    padding: 14px 18px;
    background-color: white;
    border-radius: 12px;
    color: #374151;
    font-weight: 500;
    border: 1px solid #E5E7EB;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}

/* 수정 입력창 */
.edit-input {
    width: 100%;
    padding: 14px 18px;
    background-color: white;
    border: 1px solid #E5E7EB;
    border-radius: 12px;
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

/* 수정하기 버튼 */
.edit-profile-btn {
    display: flex;
    align-items: center;
    gap: 4px;
    padding: 6px 12px;
    border-radius: 8px;
    font-size: 12px;
    font-weight: 600;
    color: #3B82F6;
    background-color: #F9FAFB;
    border: 1px solid #E5E7EB;
    transition: all 0.3s ease;
    cursor: pointer;
}

.edit-profile-btn:hover {
    font-size: 13px;
    font-weight: 700;
}

/* 비밀번호 변경 버튼 */
.password-change-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    width: 100%;
    padding: 12px 20px;
    border-radius: 12px;
    font-size: 14px;
    font-weight: 600;
    color: #3B82F6;
    background-color: #F9FAFB;
    border: 1px solid #E5E7EB;
    transition: all 0.3s ease;
    cursor: pointer;
}

.password-change-btn:hover {
    font-size: 15px;
    font-weight: 700;
}

/* 저장/취소 버튼 */
.action-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 8px 16px;
    border-radius: 20px;
    font-size: 14px;
    font-weight: 500;
    transition: all 0.2s;
    cursor: pointer;
    border: none;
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

/* Custom Scrollbar */
.custom-scrollbar::-webkit-scrollbar {
    width: 6px;
}

.custom-scrollbar::-webkit-scrollbar-track {
    background: #f1f1f1;
    border-radius: 10px;
}

.custom-scrollbar::-webkit-scrollbar-thumb {
    background: #cbd5e1;
    border-radius: 10px;
}

.custom-scrollbar::-webkit-scrollbar-thumb:hover {
    background: #94a3b8;
}

/* Title Toggle Button */
.title-toggle-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    width: 100%;
    padding: 12px 16px;
    background-color: #f9fafb;
    border: 1px solid #e5e7eb;
    border-radius: 12px;
    color: #374151;
    font-weight: 600;
    transition: all 0.3s ease;
    cursor: pointer;
}

.title-toggle-btn:hover {
    background-color: #eff6ff;
    border-color: #dbeafe;
    transform: translateY(-1px);
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

/* Fade In Animation */
@keyframes fadeIn {
    from {
        opacity: 0;
        transform: translateY(-10px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.animate-fade-in {
    animation: fadeIn 0.3s ease-out;
}
</style>