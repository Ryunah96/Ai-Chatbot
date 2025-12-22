<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useAuth } from '../../stores/auth'
import api from '../../api'
import { TrendingUp, CheckCircle, Clock, XCircle, AlertTriangle, Info, Plus, X, Edit, Trash2 } from "lucide-vue-next"
import { computed } from 'vue'

// Vue 기능: ref, onMounted
// 인증 store: 로그인 유저 정보 사용
// api: axios 인스턴스
// UI 아이콘


// 로그인한 사용자 정보 사용 (student_id)
const { currentUser } = useAuth()


// summary	카드에 표시할 출석 통계
const summary = ref({
  attendance: 0,
  late: 0,
  absent: 0
})


// records	출결 기록 목록
const records = ref([])
const loading = ref(false)


// 📌 출결 기록(records) 기준 출석률 계산
// - 출석률 = (출석 횟수 / 전체 기록 수) * 100
// - 출결 기록이 없을 경우 기본값 100% 반환
const attendanceRate = computed(() => {
  const total = records.value.length
  if (total === 0) return 100

  const attended = records.value.filter(
    (r: any) => r.status === '출석'
  ).length

  return Math.round((attended / total) * 100)
})

const showModal = ref(false) // showModal	추가/수정 모달 표시 여부
const isEditMode = ref(false) // isEditMode	현재 모달이 수정인지 신규인지
const editingId = ref(null) // editingId	수정할 데이터 ID
const newRecord = ref({
  date: new Date().toISOString().split('T')[0],
  status: '출석',
  reason: '',
  checkIn: '',
  checkOut: ''
}) // newRecord	입력 폼 데이터



// 출결 목록 로드
// 출석/지각조퇴/결석 카운팅 해서 summary에 반영
// 기록을 records에 저장
const loadAttendanceData = async () => {
  if (!currentUser.value?.student_id) return
  
  loading.value = true
  try {
    const response = await api.get(`/students/${currentUser.value.student_id}/attendance/`)
    records.value = response.data.map((r: any) => ({
      id: r.attendance_id,
      date: r.date,
      status: r.status,
      checkIn: r.check_in ? r.check_in.substring(0, 5) : '-', 
      checkOut: r.check_out ? r.check_out.substring(0, 5) : '-',
      reason: r.reason
    }))

    // Calculate summary
    summary.value.attendance = records.value.filter((r: any) => r.status === '출석').length
    summary.value.late = records.value.filter((r: any) => r.status === '조퇴' || r.status === '지각').length
    summary.value.absent = records.value.filter((r: any) => r.status === '결석').length
  } catch (error) {
    console.error('Failed to load attendance:', error)
  } finally {
    loading.value = false
  }
}

// 수정 모달
// 기존 값 newRecord로 채우고 수정 모드로 설정
const openEditModal = (record: any) => {
  isEditMode.value = true
  editingId.value = record.id
  newRecord.value = {
    date: record.date,
    status: record.status,
    reason: record.reason || '',
    checkIn: record.checkIn !== '-' ? record.checkIn : '',
    checkOut: record.checkOut !== '-' ? record.checkOut : ''
  }
  showModal.value = true
}

// 기본값 설정 후 모달 표시
const openCreateModal = () => {
  isEditMode.value = false
  editingId.value = null
  newRecord.value = {
    date: new Date().toISOString().split('T')[0],
    status: '출석',
    reason: '',
    checkIn: '',
    checkOut: ''
  }
  showModal.value = true
}


// 신규 or 수정 저장 처리
// isEditMode에 따라 PUT /attendance/{id}/ 또는 POST /students/{id}/attendance/
const addAttendance = async () => {
  if (!currentUser.value?.student_id) return
  
  try {
    const payload = {
      date: newRecord.value.date,
      status: newRecord.value.status,
      reason: newRecord.value.reason || null,
      check_in: newRecord.value.checkIn || null,
      check_out: newRecord.value.checkOut || null
    }

    if (isEditMode.value && editingId.value) {
      // Update existing record
      await api.put(`/attendance/${editingId.value}/`, {
        ...payload,
        student: currentUser.value.student_id
      })
      alert('출결 기록이 수정되었습니다!')
    } else {
      // Create new record
      await api.post(`/students/${currentUser.value.student_id}/attendance/`, payload)
      alert('출결 기록이 추가되었습니다!')
    }
    
    showModal.value = false
    newRecord.value = {
      date: new Date().toISOString().split('T')[0],
      status: '출석',
      reason: '',
      checkIn: '',
      checkOut: ''
    }
    await loadAttendanceData()
  } catch (error) {
    console.error('Failed to save attendance:', error)
    alert('출결 저장 실패')
  }
}


// 삭제
// DELETE /attendance/{id}/ 요청 -> 테이블 갱신
const deleteAttendance = async (id: number) => {
  if (!confirm('정말 삭제하시겠습니까?')) return
  
  try {
    await api.delete(`/attendance/${id}/`)
    alert('출결 기록이 삭제되었습니다!')
    await loadAttendanceData()
  } catch (error) {
    console.error('Failed to delete attendance:', error)
    alert('삭제 실패')
  }
}


onMounted(() => {
  loadAttendanceData()
})


// 상태에 따른 아이콘 및 색상
// 출석 : 초록, 지각&조퇴 : 노랑, 결석 : 빨강
const statusIcon = (s: string) =>
  s === "출석" ? CheckCircle :
  s === "지각" || s === "조퇴" ? Clock :
  XCircle

const statusColor = (s: string) =>
  s === "출석" ? "bg-green-100 text-green-600" :
  s === "지각" || s === "조퇴" ? "bg-yellow-100 text-yellow-600" :
  "bg-red-100 text-red-600"


</script>


<template>
  <div class="page-wrapper">
    <div class="content-container">

      <!-- Header Section -->
      <div class="header-section">
        <h2 class="text-2xl font-bold text-gray-800">출결 관리</h2>
        <p class="text-sm text-gray-400 mt-1">Attendance Management System</p>
      </div>

      <!-- 1. Stats Dashboard (Assistant Bubble) -->
      <div class="message-item assistant">
        <div class="message-bubble assistant w-full">
            <span class="text-xs font-bold text-gray-400 mb-3 block">ATTENDANCE DASHBOARD</span>
            
            <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
                <!-- 출석률 -->
                <div class="stat-item">
                    <div class="flex items-center justify-center gap-2 mb-2">
                        <span class="text-xs text-gray-500">출석률</span>
                        <TrendingUp size="14" class="text-blue-500" />
                    </div>
                    <p class="text-xl font-bold text-gray-800">
                        {{ attendanceRate }}%
                    </p>
                </div>

                <!-- 출석 -->
                <div class="stat-item">
                    <div class="flex items-center justify-center gap-2 mb-2">
                        <span class="text-xs text-gray-500">출석</span>
                        <CheckCircle size="14" class="text-green-500" />
                    </div>
                    <p class="text-xl font-bold text-gray-800">
                        {{ summary.attendance }}회
                    </p>
                </div>

                <!-- 지각/조퇴 -->
                <div class="stat-item">
                    <div class="flex items-center justify-center gap-2 mb-2">
                        <span class="text-xs text-gray-500">지각/조퇴</span>
                        <Clock size="14" class="text-yellow-500" />
                    </div>
                    <p class="text-xl font-bold text-gray-800">
                        {{ summary.late }}회
                    </p>
                </div>

                <!-- 결석 -->
                <div class="stat-item">
                    <div class="flex items-center justify-center gap-2 mb-2">
                        <span class="text-xs text-gray-500">결석</span>
                        <XCircle size="14" class="text-red-500" />
                    </div>
                    <p class="text-xl font-bold text-gray-800">
                        {{ summary.absent }}회
                    </p>
                </div>
            </div>
        </div>
      </div>

      <!-- 2. Alerts & Rules (System Bubble) -->
      <div class="message-item assistant">
        <div class="message-bubble assistant highlight-bubble w-full">
            <div class="flex flex-col gap-3">
                <!-- Warning Alert -->
                <div v-if="summary.late > 5" class="flex items-start gap-2 text-yellow-700 bg-yellow-50/50 p-3 rounded-lg">
                    <AlertTriangle size="16" class="mt-0.5 flex-shrink-0" />
                    <span class="text-sm font-medium">지각/조퇴 {{ summary.late }}회 기록으로 근태 주의 대상입니다.</span>
                </div>

                <!-- Rules -->
                <div class="flex flex-col gap-2">
                    <div class="flex items-center gap-2 text-blue-700">
                        <Info size="16" />
                        <span class="text-sm font-bold">SSAFY 출결 규정 안내</span>
                    </div>
                    <ul class="text-xs text-blue-600/80 space-y-1 pl-6 list-disc">
                        <li>지각/조퇴/외출 3회 = 결석 1회</li>
                        <li>공가 3일, 사유결석 2일 포함 총 결석 5회 초과 시 수료 불가</li>
                        <li>08:30 ~ 09:00 입실 완료 / 18:00 ~ 18:30 퇴실 완료 필수</li>
                    </ul>
                </div>
            </div>
        </div>
      </div>

      <!-- 3. Attendance Table (Assistant Bubble) -->
      <div class="message-item assistant">
        <div class="message-bubble assistant w-full !p-0 overflow-hidden">
            <!-- Table Header Action -->
            <div class="p-4 border-b border-gray-100 flex justify-between items-center bg-gray-50/50">
                <span class="text-xs font-bold text-gray-400">HISTORY LOG</span>
                <button 
                    @click="openCreateModal"
                    class="attendance-add-btn">
                    <Plus size="14" />
                    기록 추가
                </button>
            </div>

            <!-- Table Content -->
            <div class="overflow-x-auto">
                <table class="w-full text-sm text-left">
                    <thead class="text-xs text-gray-500 uppercase bg-gray-50/30 border-b border-gray-100">
                        <tr>
                            <th class="px-6 py-3 font-medium">날짜</th>
                            <th class="px-6 py-3 font-medium">상태</th>
                            <th class="px-6 py-3 font-medium">입실</th>
                            <th class="px-6 py-3 font-medium">퇴실</th>
                            <th class="px-6 py-3 font-medium text-center">관리</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr v-if="loading">
                            <td colspan="5" class="px-6 py-8 text-center text-gray-400">데이터를 불러오는 중...</td>
                        </tr>
                        <tr v-else-if="records.length === 0">
                            <td colspan="5" class="px-6 py-8 text-center text-gray-400">출결 기록이 없습니다.</td>
                        </tr>
                        <tr v-else v-for="r in records" :key="r.date" class="border-b border-gray-50 hover:bg-gray-50/50 transition last:border-0">
                            <td class="px-6 py-4 font-medium text-gray-700">{{ r.date }}</td>
                            <td class="px-6 py-4">
                                <span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium"
                                    :class="statusColor(r.status)">
                                    <component :is="statusIcon(r.status)" size="12" />
                                    {{ r.status }}
                                </span>
                            </td>
                            <td class="px-6 py-4 text-gray-500">{{ r.checkIn }}</td>
                            <td class="px-6 py-4 text-gray-500">{{ r.checkOut }}</td>
                            <td class="px-6 py-4 text-center">
                                <div class="flex items-center justify-center gap-2">
                                    <button @click="openEditModal(r)" class="text-gray-400 hover:text-blue-500 transition">
                                        <Edit size="14" />
                                    </button>
                                    <button @click="deleteAttendance(r.id)" class="text-gray-400 hover:text-red-500 transition">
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
            <h3 class="font-bold text-gray-800">{{ isEditMode ? '기록 수정' : '새 기록 추가' }}</h3>
            <button @click="showModal = false" class="text-gray-400 hover:text-gray-600">
                <X size="20" />
            </button>
        </div>
        
        <form @submit.prevent="addAttendance" class="p-6 space-y-5">
            <div class="space-y-1.5">
                <label class="text-xs font-bold text-gray-500 ml-1">날짜</label>
                <input 
                    v-model="newRecord.date" 
                    type="date" 
                    required
                    class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm" />
            </div>

            <div class="space-y-1.5">
                <label class="text-xs font-bold text-gray-500 ml-1">상태</label>
                <select 
                    v-model="newRecord.status"
                    class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm appearance-none">
                    <option>출석</option>
                    <option>지각</option>
                    <option>조퇴</option>
                    <option>결석</option>
                </select>
            </div>

            <div class="grid grid-cols-2 gap-4">
                <div class="space-y-1.5">
                    <label class="text-xs font-bold text-gray-500 ml-1">입실 시간 (선택)</label>
                    <input 
                        v-model="newRecord.checkIn" 
                        type="time" 
                        class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm" />
                </div>
                <div class="space-y-1.5">
                    <label class="text-xs font-bold text-gray-500 ml-1">퇴실 시간 (선택)</label>
                    <input 
                        v-model="newRecord.checkOut" 
                        type="time" 
                        class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm" />
                </div>
            </div>

            <div class="space-y-1.5">
                <label class="text-xs font-bold text-gray-500 ml-1">사유 (선택)</label>
                <textarea 
                    v-model="newRecord.reason"
                    rows="3"
                    class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm resize-none"
                    placeholder="사유를 입력해주세요"></textarea>
            </div>

            <div class="flex gap-3 pt-2">
                <button 
                    type="button"
                    @click="showModal = false"
                    class="attendance-action-btn cancel">
                    취소
                </button>
                <button 
                    type="submit"
                    class="attendance-action-btn save">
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
.attendance-add-btn {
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

.attendance-add-btn:hover {
    font-size: 13px;
    font-weight: 800;
}

.attendance-action-btn {
    flex: 1;
    padding: 12px;
    border-radius: 12px;
    font-size: 14px;
    font-weight: 700;
    transition: all 0.3s ease;
    cursor: pointer;
    border: none;
}

.attendance-action-btn:hover {
    font-size: 15px;
    font-weight: 800;
}

.attendance-action-btn.cancel {
    background-color: #f3f4f6;
    color: #4b5563;
}

.attendance-action-btn.cancel:hover {
    background-color: #e5e7eb;
}

.attendance-action-btn.save {
    background-color: #3b82f6;
    color: white;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
}

.attendance-action-btn.save:hover {
    background-color: #2563eb;
    box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
}


</style>
