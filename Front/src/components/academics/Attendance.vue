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
  reason: ''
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
      checkIn: r.check_in || '-', 
      checkOut: r.check_out || '-',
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
    reason: record.reason || ''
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
    reason: ''
  }
  showModal.value = true
}


// 신규 or 수정 저장 처리
// isEditMode에 따라 PUT /attendance/{id}/ 또는 POST /students/{id}/attendance/
const addAttendance = async () => {
  if (!currentUser.value?.student_id) return
  
  try {
    if (isEditMode.value && editingId.value) {
      // Update existing record
      await api.put(`/attendance/${editingId.value}/`, {
        date: newRecord.value.date,
        status: newRecord.value.status,
        reason: newRecord.value.reason || null,
        student: currentUser.value.student_id
      })
      alert('출결 기록이 수정되었습니다!')
    } else {
      // Create new record
      await api.post(`/students/${currentUser.value.student_id}/attendance/`, {
        date: newRecord.value.date,
        status: newRecord.value.status,
        reason: newRecord.value.reason || null
      })
      alert('출결 기록이 추가되었습니다!')
    }
    
    showModal.value = false
    newRecord.value = {
      date: new Date().toISOString().split('T')[0],
      status: '출석',
      reason: ''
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
  <div class="max-w-6xl mx-auto pb-10">

    <!-- Header with Add Button -->
    <div class="flex items-center justify-between mb-8">
      <h2 class="saas-title text-2xl">출결 관리</h2>
      <button 
        @click="openCreateModal"
        class="flex items-center gap-2 px-4 py-2 btn-primary rounded-lg transition">
        <Plus size="18" />
        출결 추가
      </button>
    </div>

  <!-- 상단 요약 카드 -->
  <div class="max-w-6xl mx-auto grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">

    <!-- 출석률 -->
    <div class="saas-card p-5 flex flex-col justify-center">
      <div class="flex items-center justify-between mb-4">
        <p class="text-[var(--text-muted)] text-sm font-medium">출석률</p>
        <div class="p-2 bg-blue-50 rounded-lg">
          <TrendingUp size="18" class="text-[var(--primary-blue)]" />
        </div>
      </div>
      <p class="text-3xl font-bold text-[var(--text-title)]">
        {{ attendanceRate }}%
      </p>
    </div>

    <!-- 출석 -->
    <div class="saas-card p-5 flex flex-col justify-center">
      <div class="flex justify-between items-center mb-4">
        <p class="text-[var(--text-muted)] text-sm font-medium">출석</p>
        <div class="p-2 bg-green-50 rounded-lg">
          <CheckCircle size="18" class="text-green-500" />
        </div>
      </div>
      <p class="text-3xl font-bold text-[var(--text-title)]">{{ summary.attendance }}회</p>
    </div>

    <!-- 지각 -->
    <div class="saas-card p-5 flex flex-col justify-center">
      <div class="flex justify-between items-center mb-4">
        <p class="text-[var(--text-muted)] text-sm font-medium">지각/조퇴</p>
        <div class="p-2 bg-yellow-50 rounded-lg">
          <Clock size="18" class="text-yellow-500" />
        </div>
      </div>
      <p class="text-3xl font-bold text-[var(--text-title)]">{{ summary.late }}회</p>
    </div>

    <!-- 결석 -->
    <div class="saas-card p-5 flex flex-col justify-center">
      <div class="flex justify-between items-center mb-4">
        <p class="text-[var(--text-muted)] text-sm font-medium">결석</p>
        <div class="p-2 bg-red-50 rounded-lg">
          <XCircle size="18" class="text-red-500" />
        </div>
      </div>
      <p class="text-3xl font-bold text-[var(--text-title)]">{{ summary.absent }}회</p>
    </div>

  </div>

    <!-- Alert -->
    <div v-if="summary.late > 5" class="bg-yellow-50 border border-yellow-200 rounded-md p-4 text-yellow-700 text-sm flex items-start gap-2 mb-6">
      <AlertTriangle size="18" class="mt-0.5" />
      지각/조퇴 {{ summary.late }}회 기록으로 근태 주의 대상입니다.
    </div>

    <!-- 규정 -->
    <div class="bg-blue-50 border border-blue-200 rounded-xl px-6 py-6 mb-6 text-center">
      <div class="flex items-center justify-center gap-2 mb-4 font-bold text-blue-700">
        <Info size="20" class="opacity-80" />
        <span class="text-lg">SSAFY 출결 규정</span>
      </div>

      <ul class="text-base text-blue-700 space-y-2 inline-block text-left">
        <li>• 지각/조퇴/외출 3회 = 결석 1회</li>
        <li>• 공가 3일, 사유결석 2일 포함 총 결석 5회 초과 시 수료 불가</li>
        <li>• 08:30 ~ 09:00 입실 완료 필수</li>
        <li>• 18:00 ~ 18:30 퇴실 완료 필수</li>
      </ul>
    </div>

    <!-- 테이블 -->
    <div class="saas-card !p-0 overflow-hidden">
      <div class="p-4 bg-gray-50 border-b border-[var(--border-light)]">
        <h3 class="saas-title text-sm">출결 기록 상세</h3>
      </div>
      <div v-if="loading" class="p-8 text-center text-gray-500">
        Loading...
      </div>
      <div v-else-if="records.length === 0" class="p-8 text-center text-gray-500">
        출결 기록이 없습니다
      </div>
      <table v-else class="w-full text-sm">
        <thead class="bg-gray-50/50 border-b border-[var(--border-light)]">
          <tr>
            <th class="px-6 py-4 text-left text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">날짜</th>
            <th class="px-6 py-4 text-left text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">상태</th>
            <th class="px-6 py-4 text-left text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">입실 시간</th>
            <th class="px-6 py-4 text-left text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">퇴실 시간</th>
            <th class="px-6 py-4 text-center text-xs font-semibold text-[var(--text-muted)] uppercase tracking-wider">관리</th>
          </tr>
        </thead>

        <tbody>
          <tr v-for="r in records" :key="r.date" class="hover:bg-gray-50">
            <td class="px-6 py-3">{{ r.date }}</td>

            <td class="px-6 py-3">
              <div class="flex items-center gap-2">
                <component :is="statusIcon(r.status)" size="18"
                  :class="statusColor(r.status).split(' ')[1]" />

                <span class="px-3 py-1 rounded-full font-medium"
                  :class="statusColor(r.status)">
                  {{ r.status }}
                </span>
              </div>
            </td>

            <td class="px-6 py-3">{{ r.checkIn }}</td>
            <td class="px-6 py-3">{{ r.checkOut }}</td>
            
            <td class="px-6 py-3 text-center">
              <div class="flex items-center justify-center gap-2">
                <button 
                  @click="openEditModal(r)"
                  class="p-1.5 text-blue-600 hover:bg-blue-50 rounded-lg transition"
                  title="수정">
                  <Edit size="16" />
                </button>
                <button 
                  @click="deleteAttendance(r.id)"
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
          <h3 class="text-xl font-semibold text-gray-800">{{ isEditMode ? '출결 수정' : '출결 추가' }}</h3>
          <button @click="showModal = false" class="text-gray-500 hover:text-gray-700">
            <X size="24" />
          </button>
        </div>

        <form @submit.prevent="addAttendance" class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">날짜</label>
              <input 
                v-model="newRecord.date" 
                type="date" 
                required
                class="saas-input" />
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">상태</label>
              <select 
                v-model="newRecord.status"
                class="saas-input">
              <option>출석</option>
              <option>지각</option>
              <option>조퇴</option>
              <option>결석</option>
            </select>
          </div>

          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">사유 (선택)</label>
              <textarea 
                v-model="newRecord.reason"
                rows="3"
                class="saas-input"
                placeholder="결석 또는 지각 사유를 입력하세요"></textarea>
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

    <!-- Footer -->
    <p class="text-xs text-gray-400 text-center mt-6">
      © 2025 SSAFY AI 비서, Samsung SW Academy For Youth.
    </p>

  </div>
</template>
