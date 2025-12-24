<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useAuth } from '../../stores/auth'
import api from '../../api'
import { TrendingUp, CheckCircle, Clock, XCircle, AlertTriangle, Info, Plus, X, Edit, Pencil, Trash2, Camera, Upload, ChevronLeft, ChevronRight } from "lucide-vue-next"
import { computed } from 'vue'

const { currentUser } = useAuth()

const summary = ref({
  attendance: 0,
  late: 0,
  absent: 0
})

const records = ref([])
const loading = ref(false)

const currentMonth = ref(new Date().toISOString().substring(0, 7))
const calendarDays = ref([])
const monthlyStats = ref({
  totalDays: 0,
  attendance: 0,
  late: 0,
  earlyLeave: 0,
  outing: 0,
  absent: 0,
  excused: 0
})

const isWarning = computed(() => {
  const s = monthlyStats.value
  // 결석 2회 이상 OR (지각+조퇴+외출) 3회 이상
  const penaltyPoints = s.late + s.earlyLeave + s.outing
  return s.absent >= 2 || penaltyPoints >= 3
})

const attendanceRate = computed(() => {
  const total = records.value.length
  if (total === 0) return 100
  const attended = records.value.filter((r: any) => r.status === '출석').length
  return Math.round((attended / total) * 100)
})

// ... (existing code)

const calculateMonthlyStats = () => {
  const monthRecords = records.value.filter((r: any) => {
    return r.date.startsWith(currentMonth.value) && r.status && r.status !== '-'
  })
  
  monthlyStats.value = {
    totalDays: monthRecords.length,
    attendance: monthRecords.filter((r: any) => r.status === '출석').length,
    late: monthRecords.filter((r: any) => r.status === '지각').length,
    earlyLeave: monthRecords.filter((r: any) => r.status === '조퇴').length,
    outing: monthRecords.filter((r: any) => r.status === '외출').length,
    absent: monthRecords.filter((r: any) => r.status === '결석').length,
    excused: monthRecords.filter((r: any) => r.status === '인정결석').length
  }
}

const showModal = ref(false)
const isEditMode = ref(false)
const editingId = ref(null)
const newRecord = ref({
  date: new Date().toISOString().split('T')[0],
  status: '출석',
  reason: '',
  checkIn: '',
  checkOut: ''
})

const showOcrModal = ref(false)
const selectedImage = ref(null)
const imagePreview = ref('')
const isProcessing = ref(false)
const ocrResult = ref(null)
const showOcrPreview = ref(false)

const showResultModal = ref(false)
const resultConfig = ref({
  type: 'success',
  title: '',
  message: '',
  ocrSummary: null as { created: number; skipped: number } | null
})

const openResultModal = (title: string, message: string, type: 'success' | 'error' = 'success', ocrSummary = null) => {
  resultConfig.value = {
    type,
    title,
    message,
    ocrSummary
  }
  showResultModal.value = true
}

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

    summary.value.attendance = records.value.filter((r: any) => r.status === '출석').length
    summary.value.late = records.value.filter((r: any) => r.status === '조퇴' || r.status === '지각').length
    summary.value.absent = records.value.filter((r: any) => r.status === '결석').length
    
    generateCalendar()
    calculateMonthlyStats()
  } catch (error) {
    console.error('Failed to load attendance:', error)
  } finally {
    loading.value = false
  }
}

const generateCalendar = () => {
  const [year, month] = currentMonth.value.split('-').map(Number)
  const firstDay = new Date(year, month - 1, 1)
  const lastDay = new Date(year, month, 0)
  const firstDayOfWeek = firstDay.getDay()
  
  const days = []
  let paddingCount = 0
  if (firstDayOfWeek >= 1 && firstDayOfWeek <= 5) {
    paddingCount = firstDayOfWeek - 1
  }
  
  for (let i = 0; i < paddingCount; i++) {
    days.push({ date: null, isCurrentMonth: false })
  }
  
  for (let day = 1; day <= lastDay.getDate(); day++) {
    const dateObj = new Date(year, month - 1, day)
    const dayOfWeek = dateObj.getDay()
    
    if (dayOfWeek >= 1 && dayOfWeek <= 5) {
      days.push({
        date: `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`,
        isCurrentMonth: true
      })
    }
  }
  
  calendarDays.value = days
}

const getRecordForDate = (date: string) => {
  return records.value.find((r: any) => r.date === date)
}

const changeMonth = (offset: number) => {
  const [year, month] = currentMonth.value.split('-').map(Number)
  const newDate = new Date(year, month - 1 + offset, 1)
  currentMonth.value = `${newDate.getFullYear()}-${String(newDate.getMonth() + 1).padStart(2, '0')}`
  generateCalendar()
  calculateMonthlyStats()
}

const monthlyAttendanceRate = computed(() => {
  const stats = monthlyStats.value
  const total = stats.totalDays
  if (total === 0) return 0
  const attendedCount = stats.attendance + stats.late + stats.earlyLeave + stats.excused
  return Math.round((attendedCount / total) * 100)
})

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

const openCreateModalForDate = (date: string) => {
  isEditMode.value = false
  editingId.value = null
  newRecord.value = {
    date: date,
    status: '출석',
    reason: '',
    checkIn: '',
    checkOut: ''
  }
  showModal.value = true
}

const addAttendance = async () => {
  if (!currentUser.value?.student_id) return
  
  try {
    // '공가'인 경우 '인정결석'으로 매핑하고 시간 필드 무시
    const finalStatus = newRecord.value.status === '공가' ? '인정결석' : newRecord.value.status
    
    const payload = {
      date: newRecord.value.date,
      status: finalStatus,
      reason: newRecord.value.reason || null,
      check_in: (finalStatus === '인정결석' || finalStatus === '결석') ? null : (newRecord.value.checkIn || null),
      check_out: (finalStatus === '인정결석' || finalStatus === '결석') ? null : (newRecord.value.checkOut || null)
    }

    if (isEditMode.value && editingId.value) {
      await api.put(`/attendance/${editingId.value}/`, {
        ...payload,
        student: currentUser.value.student_id
      })
      openResultModal('수정 완료', '출결 기록이 성공적으로 수정되었습니다.')
    } else {
      await api.post(`/students/${currentUser.value.student_id}/attendance/`, payload)
      openResultModal('추가 완료', '출결 기록이 성공적으로 추가되었습니다.')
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
    openResultModal('저장 실패', '출결 정보를 저장하는 중 오류가 발생했습니다.', 'error')
  }
}

const openOcrModal = () => {
  showOcrModal.value = true
  selectedImage.value = null
  imagePreview.value = ''
  ocrResult.value = null
  showOcrPreview.value = false
}

const resizeImage = (file: File, maxWidth: number = 1024, maxHeight: number = 1024): Promise<Blob> => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = (e) => {
      const img = new Image();
      img.onload = () => {
        const canvas = document.createElement('canvas');
        let width = img.width;
        let height = img.height;

        if (width > height) {
          if (width > maxWidth) {
            height *= maxWidth / width;
            width = maxWidth;
          }
        } else {
          if (height > maxHeight) {
            width *= maxHeight / height;
            height = maxHeight;
          }
        }

        canvas.width = width;
        canvas.height = height;
        const ctx = canvas.getContext('2d');
        if (!ctx) return reject('Failed to get canvas context');
        ctx.drawImage(img, 0, 0, width, height);

        canvas.toBlob((blob) => {
          if (blob) resolve(blob);
          else reject('Canvas toBlob failed');
        }, 'image/jpeg', 0.85);
      };
      img.onerror = () => reject('Image load error');
      img.src = e.target?.result as string;
    };
    reader.onerror = () => reject('FileReader error');
    reader.readAsDataURL(file);
  });
};

const handleImageSelect = async (event: Event) => {
  const target = event.target as HTMLInputElement
  if (target.files && target.files[0]) {
    const file = target.files[0]
    
    if (!['image/png', 'image/jpeg', 'image/jpg'].includes(file.type)) {
      openResultModal('형식 오류', '지원하지 않는 파일 형식입니다. (PNG, JPG만 가능)', 'error')
      return
    }

    try {
      isProcessing.value = true
      const resizedBlob = await resizeImage(file)
      const resizedFile = new File([resizedBlob], file.name.replace(/\.[^/.]+$/, "") + ".jpg", { type: 'image/jpeg' })
      selectedImage.value = resizedFile
      
      const reader = new FileReader()
      reader.onload = (e) => {
        imagePreview.value = e.target?.result as string
      }
      reader.readAsDataURL(resizedFile)
    } catch (error) {
      console.error('Image processing failed:', error)
      openResultModal('이미지 처리 오류', '이미지를 처리하는 중 문제가 발생했습니다.', 'error')
    } finally {
      isProcessing.value = false
    }
  }
}

const processOcr = async () => {
  if (!selectedImage.value) {
    openResultModal('이미지 미선택', '스캔할 이미지를 먼저 선택해주세요.', 'error')
    return
  }
  
  isProcessing.value = true
  
  try {
    const formData = new FormData()
    formData.append('image', selectedImage.value)
    
    const response = await api.post(
      `/students/${currentUser.value.student_id}/attendance/ocr/`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      }
    )
    
    if (response.data.success) {
      ocrResult.value = response.data
      showOcrPreview.value = true
      
      const created = response.data.created_count
      const skipped = response.data.skipped_count
      openResultModal('스캔 완료', '출결 데이터를 성공적으로 분석하고 등록했습니다.', 'success', {
        created: created,
        skipped: skipped
      })
      
      await loadAttendanceData()
      showOcrModal.value = false
    } else {
      openResultModal('스캔 실패', response.data.error || '알 수 없는 오류가 발생했습니다.', 'error')
    }
  } catch (error: any) {
    console.error('OCR 처리 실패:', error)
    openResultModal('오류 발생', error.response?.data?.error || error.message, 'error')
  } finally {
    isProcessing.value = false
  }
}

const deleteAttendance = async (id: number) => {
  if (!confirm('정말 삭제하시겠습니까?')) return
  
  try {
    await api.delete(`/attendance/${id}/`)
    openResultModal('삭제 완료', '출결 기록이 정상적으로 삭제되었습니다.')
    await loadAttendanceData()
  } catch (error) {
    console.error('Failed to delete attendance:', error)
    openResultModal('삭제 실패', '기록을 삭제하는 중 문제가 발생했습니다.', 'error')
  }
}

onMounted(() => {
  loadAttendanceData()
})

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
    <div v-if="isProcessing" class="loading-overlay">
      <div class="loading-spinner-container">
        <div class="loading-spinner"></div>
        <p class="loading-text">출결 데이터를 분석 중입니다...</p>
      </div>
    </div>

    <div class="content-container" :class="{ 'warning-glow': isWarning }">
      <div class="header-section">
        <h2 class="text-2xl font-bold text-gray-800">출결 관리</h2>
        <p class="text-sm text-gray-400 mt-1">Attendance Management System</p>
      </div>

      <div class="message-item assistant">
        <div class="message-bubble assistant w-full">
            <span class="text-xs font-bold text-gray-400 mb-3 block">ATTENDANCE DASHBOARD</span>
            
            <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div class="stat-item">
                    <div class="flex items-center justify-center gap-2 mb-2">
                        <span class="text-xs text-gray-500">출석률</span>
                        <TrendingUp size="14" class="text-blue-500" />
                    </div>
                    <p class="text-xl font-bold text-gray-800">{{ attendanceRate }}%</p>
                </div>

                <div class="stat-item">
                    <div class="flex items-center justify-center gap-2 mb-2">
                        <span class="text-xs text-gray-500">출석</span>
                        <CheckCircle size="14" class="text-green-500" />
                    </div>
                    <p class="text-xl font-bold text-gray-800">{{ summary.attendance }}회</p>
                </div>

                <div class="stat-item">
                    <div class="flex items-center justify-center gap-2 mb-2">
                        <span class="text-xs text-gray-500">지각/조퇴</span>
                        <Clock size="14" class="text-yellow-500" />
                    </div>
                    <p class="text-xl font-bold text-gray-800">{{ summary.late }}회</p>
                </div>

                <div class="stat-item">
                    <div class="flex items-center justify-center gap-2 mb-2">
                        <span class="text-xs text-gray-500">결석</span>
                        <XCircle size="14" class="text-red-500" />
                    </div>
                    <p class="text-xl font-bold text-gray-800">{{ summary.absent }}회</p>
                </div>
            </div>
        </div>
      </div>

      <div class="message-item assistant">
        <div class="message-bubble assistant highlight-bubble w-full">
            <div class="flex flex-col gap-3">
                <div v-if="summary.late > 5" class="flex items-start gap-2 text-yellow-700 bg-yellow-50/50 p-3 rounded-lg">


                </div>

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

      <div class="message-item assistant">
        <div class="message-bubble assistant w-full !p-0 overflow-hidden">
            <div class="p-4 border-b border-gray-100 flex justify-between items-center bg-gray-50/50">
                <div class="flex items-center gap-3">
                  <button @click="changeMonth(-1)" class="p-2 hover:bg-gray-200 rounded-lg transition">
                    <ChevronLeft size="20" class="text-gray-600" />
                  </button>
                  <span class="text-lg font-bold text-gray-800">{{ currentMonth.replace('-', '.') }}</span>
                  <button @click="changeMonth(1)" class="p-2 hover:bg-gray-200 rounded-lg transition">
                    <ChevronRight size="20" class="text-gray-600" />
                  </button>
                </div>
                <div class="flex gap-2">
                  <button @click="openOcrModal" class="attendance-add-btn">
                      <Camera size="14" />
                      캘린더 스캔
                  </button>
                  <button @click="openCreateModal" class="attendance-add-btn">
                      <Plus size="14" />
                      기록 추가
                  </button>
                </div>
            </div>
            
            <div class="p-6 border-b border-gray-100 bg-gradient-to-br from-blue-50 to-purple-50">
              <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div class="flex items-center justify-center">
                  <div class="relative w-32 h-32">
                    <svg class="transform -rotate-90 w-32 h-32">
                      <circle cx="64" cy="64" r="56" stroke="#E5E7EB" stroke-width="12" fill="none" />
                      <circle 
                        cx="64" cy="64" r="56" 
                        stroke="#3b82f6"
                        stroke-width="12" 
                        fill="none"
                        :stroke-dasharray="`${2 * Math.PI * 56}`"
                        :stroke-dashoffset="`${2 * Math.PI * 56 * (1 - monthlyAttendanceRate / 100)}`"
                        class="transition-all duration-500" />
                    </svg>
                    <div class="absolute inset-0 flex items-center justify-center flex-col">
                      <span class="text-xs text-gray-500">출석률</span>
                      <span class="text-2xl font-bold text-gray-800">{{ monthlyAttendanceRate }}%</span>
                    </div>
                  </div>
                </div>
                
                <div class="flex-1">
                  <div class="grid grid-cols-2 gap-3 mb-3">
                    <div class="bg-white rounded-lg p-3 border border-gray-200">
                      <div class="flex items-center gap-2 mb-1">
                        <CheckCircle size="14" class="text-green-500" />
                        <span class="text-xs text-gray-500">출석</span>
                      </div>
                      <p class="text-lg font-bold text-gray-800">{{ monthlyStats.attendance }}일</p>
                    </div>
                    <div class="bg-white rounded-lg p-3 border border-gray-200">
                      <div class="flex items-center gap-2 mb-1">
                        <Clock size="14" class="text-yellow-500" />
                        <span class="text-xs text-gray-500">지각</span>
                      </div>
                      <p class="text-lg font-bold text-gray-800">{{ monthlyStats.late }}일</p>
                    </div>
                    <div class="bg-white rounded-lg p-3 border border-gray-200">
                      <div class="flex items-center gap-2 mb-1">
                        <Clock size="14" class="text-orange-500" />
                        <span class="text-xs text-gray-500">조퇴</span>
                      </div>
                      <p class="text-lg font-bold text-gray-800">{{ monthlyStats.earlyLeave }}일</p>
                    </div>
                    <div class="bg-white rounded-lg p-3 border border-gray-200">
                      <div class="flex items-center gap-2 mb-1">
                        <XCircle size="14" class="text-red-500" />
                        <span class="text-xs text-gray-500">결석</span>
                      </div>
                      <p class="text-lg font-bold text-gray-800">{{ monthlyStats.absent }}일</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <div class="px-6 pt-6 pb-4">
                <div class="text-[13px] font-bold text-gray-600 flex items-center gap-2">
                    <div class="w-1 h-3 bg-gray-400 rounded-full"></div>
                    총 수업일수: {{ monthlyStats.totalDays }}일
                </div>
            </div>

            <div class="px-6 pb-8">
              <div class="grid grid-cols-5 border-t border-l border-gray-200">
                <div v-for="day in ['월', '화', '수', '목', '금']" :key="day" 
                     class="text-center text-sm font-medium text-gray-600 py-3 border-r border-b border-gray-200 bg-gray-50">
                  {{ day }}
                </div>
              </div>

              <div class="grid grid-cols-5 border-l border-gray-200">
                <div 
                  v-for="(day, index) in calendarDays" 
                  :key="day.date || index"
                  @click="() => { if (day.date) { const record = getRecordForDate(day.date); if (record) openEditModal(record); } }"
                  :class="[
                    'ssafy-calendar-cell',
                    !day.date && 'empty-cell',
                    day.date === new Date().toISOString().split('T')[0] && 'today'
                  ]">
                  <div v-if="day.date" :class="[
                    'date-number',
                    day.date === new Date().toISOString().split('T')[0] && 'today-number'
                  ]">
                    {{ parseInt(day.date.split('-')[2]) }}
                  </div>
                  
                  <div v-if="day.date && getRecordForDate(day.date)" class="ssafy-attendance-info">
                    <template v-if="getRecordForDate(day.date).status !== '결석' && getRecordForDate(day.date).checkIn !== '-'">
                      <div class="ssafy-time-row">
                        <span class="ssafy-time-label">입실</span>
                        <span class="ssafy-time-value">{{ getRecordForDate(day.date).checkIn }}</span>
                      </div>
                      <div class="ssafy-time-row">
                        <span class="ssafy-time-label">퇴실</span>
                        <span class="ssafy-time-value">{{ getRecordForDate(day.date).checkOut }}</span>
                      </div>
                    </template>

                    <div v-if="['조퇴', '지각', '인정결석', '공가', '결석'].includes(getRecordForDate(day.date).status) || (getRecordForDate(day.date).status === '결석' || (getRecordForDate(day.date).checkIn === '-' && getRecordForDate(day.date).status !== '인정결석' && getRecordForDate(day.date).status !== '공가'))" 
                         :class="[
                           'ssafy-status-badge',
                           (getRecordForDate(day.date).status === '결석' || (getRecordForDate(day.date).checkIn === '-' && getRecordForDate(day.date).status !== '인정결석' && getRecordForDate(day.date).status !== '공가')) ? 'badge-top-left' : 'badge-normal',
                           (getRecordForDate(day.date).status === '조퇴' || getRecordForDate(day.date).status === '지각') && 'badge-pill-orange',
                           (getRecordForDate(day.date).status === '인정결석' || getRecordForDate(day.date).status === '공가') && 'badge-pill-yellow',
                           (getRecordForDate(day.date).status === '결석' || (getRecordForDate(day.date).checkIn === '-' && getRecordForDate(day.date).status !== '인정결석' && getRecordForDate(day.date).status !== '공가')) && 'badge-pill-red'
                         ]">
                      {{ (getRecordForDate(day.date).status === '결석' || (getRecordForDate(day.date).checkIn === '-' && getRecordForDate(day.date).status !== '인정결석' && getRecordForDate(day.date).status !== '공가')) ? '임의결석' : (getRecordForDate(day.date).status === '공가' ? '인정결석' : getRecordForDate(day.date).status) }}
                    </div>
                  </div>

                  <div v-if="day.date && getRecordForDate(day.date)" class="delete-action-icon" 
                       @click.stop="deleteAttendance(getRecordForDate(day.date).id)">
                    <Trash2 size="13" />
                  </div>
                  <div v-else-if="day.date" class="edit-pencil-icon" 
                       @click.stop="openCreateModalForDate(day.date)">
                    <Plus size="13" />
                  </div>
                </div>
              </div>
            </div>
        </div>
      </div>
    </div>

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
                    <option>공가</option>
                </select>
            </div>

            <div class="grid grid-cols-2 gap-4">
                <div class="space-y-1.5">
                    <label class="text-xs font-bold text-gray-500 ml-1">입실 시간 (선택)</label>
                    <input 
                        v-model="newRecord.checkIn" 
                        type="time" 
                        :disabled="newRecord.status === '공가' || newRecord.status === '결석'"
                        class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm disabled:bg-gray-100 disabled:text-gray-400" />
                </div>
                <div class="space-y-1.5">
                    <label class="text-xs font-bold text-gray-500 ml-1">퇴실 시간 (선택)</label>
                    <input 
                        v-model="newRecord.checkOut" 
                        type="time" 
                        :disabled="newRecord.status === '공가' || newRecord.status === '결석'"
                        class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm disabled:bg-gray-100 disabled:text-gray-400" />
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

    <div v-if="showOcrModal" class="fixed inset-0 bg-black/30 backdrop-blur-sm flex items-center justify-center z-50 p-4">
      <div class="bg-white rounded-2xl shadow-xl w-full max-w-2xl max-h-[90vh] overflow-hidden animate-fade-in-up flex flex-col">
        <div class="px-6 py-4 border-b border-gray-100 flex justify-between items-center bg-gray-50/50 flex-shrink-0">
            <h3 class="font-bold text-gray-800">📸 출결 캘린더 스캔</h3>
            <button @click="showOcrModal = false" class="text-gray-400 hover:text-gray-600">
                <X size="20" />
            </button>
        </div>
        
        <div class="p-6 space-y-5 overflow-y-auto flex-1">
            <div class="space-y-3">
                <label class="text-xs font-bold text-gray-500 ml-1">출결 캘린더 이미지</label>
                
                <label class="ocr-upload-zone">
                    <div v-if="!imagePreview" class="upload-placeholder">
                        <Upload size="48" class="text-gray-400 mb-4" />
                        <p class="mb-2 text-sm text-gray-500 font-bold">클릭하여 이미지 선택</p>
                        <p class="text-xs text-gray-400">PNG, JPG (최대 10MB)</p>
                    </div>
                    <div v-else class="preview-container">
                        <img :src="imagePreview" class="preview-image" alt="Preview" />
                    </div>
                    <input type="file" class="hidden" accept="image/png,image/jpeg,image/jpg" @change="handleImageSelect" />
                </label>
            </div>

            <div class="bg-purple-50 border border-purple-200 rounded-xl p-4">
                <p class="text-xs text-purple-700 font-medium">
                    💡 SSAFY 출결 캘린더 스크린샷을 업로드하면 자동으로 출결 데이터를 추출하여 등록합니다.
                </p>
            </div>

            <div class="flex gap-3 pt-2">
                <button 
                    type="button"
                    @click="showOcrModal = false"
                    class="attendance-action-btn cancel"
                    :disabled="isProcessing">
                    취소
                </button>
                <button 
                    @click="processOcr"
                    class="attendance-action-btn scan-btn"
                    :disabled="!selectedImage || isProcessing">
                    <div class="flex items-center justify-center gap-2">
                        <Camera size="16" />
                        <span v-if="isProcessing">처리 중...</span>
                        <span v-else>스캔 시작</span>
                    </div>
                </button>
            </div>
      </div>
    </div>
  </div>

  <!-- 결과 모달 -->
  <div v-if="showResultModal" class="fixed inset-0 bg-black/30 backdrop-blur-md flex items-center justify-center z-[100] p-4">
    <div class="result-modal-container">
      <div class="result-modal-content">
        <!-- 아이콘 -->
        <div class="result-icon-wrapper">
          <div :class="['result-icon', resultConfig.type === 'success' ? 'success' : 'error']">
            <CheckCircle v-if="resultConfig.type === 'success'" size="40" stroke-width="2.5" />
            <XCircle v-else size="40" stroke-width="2.5" />
          </div>
        </div>

        <!-- 제목과 메시지 -->
        <h3 class="result-title">{{ resultConfig.title }}</h3>
        <p class="result-message">{{ resultConfig.message }}</p>

        <!-- OCR 요약 정보 (세로 배치) -->
        <div v-if="resultConfig.ocrSummary" class="result-summary-container">
          <div class="result-summary-item">
            <div class="summary-label">새로 생성</div>
            <div class="summary-value-wrapper">
              <span class="summary-value blue">{{ resultConfig.ocrSummary.created }}</span>
              <span class="summary-unit">개</span>
            </div>
          </div>
          
          <div class="result-summary-item">
            <div class="summary-label">건너뜀</div>
            <div class="summary-value-wrapper">
              <span class="summary-value gray">0</span>
              <span class="summary-unit">개</span>
            </div>
          </div>
          
          <div class="result-summary-item">
            <div class="summary-label">중복 제외</div>
            <div class="summary-value-wrapper">
              <span class="summary-value gray">{{ resultConfig.ocrSummary.skipped }}</span>
              <span class="summary-unit">개</span>
            </div>
          </div>
        </div>

        <!-- 확인 버튼 -->
        <button @click="showResultModal = false" class="result-confirm-btn">
          확인
        </button>
      </div>
    </div>
  </div>
</div>
</template>

<style scoped>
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
  transition: all 0.3s ease;
}

.warning-glow {
  box-shadow: 0 0 20px rgba(255, 0, 0, 0.4);
  border: 1.5px solid rgba(255, 0, 0, 0.3);
  border-radius: 12px;
  animation: pulse-red 2s infinite;
}

@keyframes pulse-red {
  0% { 
    box-shadow: 0 0 15px rgba(255, 0, 0, 0.3);
    border-color: rgba(255, 0, 0, 0.3);
  }
  50% { 
    box-shadow: 0 0 30px rgba(255, 0, 0, 0.6);
    border-color: rgba(255, 0, 0, 0.5);
  }
  100% { 
    box-shadow: 0 0 15px rgba(255, 0, 0, 0.3);
    border-color: rgba(255, 0, 0, 0.3);
  }
}

.header-section {
  text-align: center;
  margin-bottom: 1rem;
}

.message-item {
  display: flex;
  width: 100%;
  gap: 12px;
}

.message-item.assistant {
  justify-content: flex-start;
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

.stat-item {
    background-color: white;
    padding: 16px;
    border-radius: 16px;
    text-align: center;
    border: 1px solid #E5E7EB;
    box-shadow: 0 1px 2px rgba(0,0,0,0.05);
}

@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

.animate-fade-in-up {
    animation: fadeInUp 0.2s ease-out forwards;
}

.attendance-add-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 8px 16px;
    background-color: #eff6ff;
    color: #3b82f6;
    border-radius: 9999px;
    font-size: 13px;
    font-weight: 700;
    transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
    cursor: pointer;
    border: 1px solid #dbeafe;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}

.attendance-add-btn:hover {
    background-color: #dbeafe;
    transform: translateY(-1px) scale(1.02);
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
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

.attendance-action-btn.scan-btn {
    background-color: #eff6ff;
    color: #3b82f6;
    border: 1px solid #dbeafe;
}

.grid-cols-5 {
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
}

.ssafy-calendar-cell {
    position: relative;
    min-height: 120px;
    padding: 12px;
    background-color: white;
    border-right: 1px solid #E5E7EB;
    border-bottom: 1px solid #E5E7EB;
    cursor: pointer;
    transition: all 0.2s ease;
}

.ssafy-calendar-cell:hover {
    background-color: #F8FAFC;
    box-shadow: inset 0 0 0 1px #3B82F6;
    z-index: 10;
}

.edit-pencil-icon {
    position: absolute;
    bottom: 8px;
    right: 8px;
    color: #94A3B8;
    opacity: 0;
    transform: translateY(4px);
    transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
    background: white;
    padding: 4px;
    border-radius: 4px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

.ssafy-calendar-cell:hover .edit-pencil-icon {
    opacity: 1;
    transform: translateY(0);
}

.edit-pencil-icon:hover {
    color: #3B82F6;
    background: #EFF6FF;
}

.empty-cell {
    background-color: #F9FAFB !important;
    cursor: default;
}

.ssafy-calendar-cell.today {
    background-color: #EFF6FF;
}

.date-number {
    font-size: 14px;
    font-weight: 600;
    color: #374151;
    margin-bottom: 8px;
    text-align: right;
}

.today-number {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 24px;
    height: 24px;
    background-color: #3B82F6;
    color: white;
    border-radius: 50%;
    font-size: 12px;
}

.ssafy-attendance-info {
    display: flex;
    flex-direction: column;
    gap: 4px;
}

.ssafy-time-row {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
}

.ssafy-time-label {
    color: #3B82F6;
    font-weight: 500;
}

.ssafy-time-value {
    color: #3B82F6;
    font-weight: 600;
}

.ssafy-status-badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 9999px;
    font-size: 11px;
    font-weight: 600;
    margin-top: 4px;
    width: fit-content;
}

.badge-top-left {
    margin-top: 2px;
    margin-left: 2px;
}

.delete-action-icon {
    position: absolute;
    bottom: 8px;
    right: 8px;
    width: 26px;
    height: 26px;
    border-radius: 6px;
    background: white;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #EF4444;
    cursor: pointer;
    opacity: 0;
    transition: all 0.2s;
    border: 1px solid #FEE2E2;
    box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

.ssafy-calendar-cell:hover .delete-action-icon {
    opacity: 1;
}

.delete-action-icon:hover {
    background: #FEF2F2;
    transform: scale(1.1);
}

.badge-pill-orange {
    background-color: transparent;
    border: 1px solid #FB923C;
    color: #FB923C;
}

.badge-pill-yellow {
    background-color: #FEF9C3;
    border: 1px solid #FACC15;
    color: #A16207;
}

.badge-pill-red {
    background-color: transparent;
    border: 1px solid #FB7185;
    color: #FB7185;
}

.ocr-upload-zone {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    width: 100%;
    height: 380px;
    border: 2px dashed #E5E7EB;
    border-radius: 1rem;
    cursor: pointer;
    transition: all 0.2s ease;
    overflow: hidden;
    background-color: transparent;
}

.ocr-upload-zone:hover {
    border-color: #A855F7;
    background-color: rgba(250, 245, 255, 0.5);
}

.upload-placeholder {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
}

.preview-container {
    width: 100%;
    height: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 1.5rem;
}

.preview-image {
    max-width: 100%;
    max-height: 100%;
    object-fit: contain;
    border-radius: 0.5rem;
}

.loading-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    width: 100vw;
    height: 100vh;
    z-index: 9999;
    background-color: rgba(255, 255, 255, 0.4);
    backdrop-filter: blur(5px);
    display: flex;
    align-items: center;
    justify-content: center;
    animation: fadeIn 0.3s ease-out;
}

.loading-spinner-container {
    background-color: #eff6ff;
    padding: 2.5rem 3.5rem;
    border-radius: 1.5rem;
    box-shadow: 0 20px 25px -5px rgba(59, 130, 246, 0.1);
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 1.25rem;
    border: 1px solid #dbeafe;
}

.loading-spinner {
    width: 48px;
    height: 48px;
    border: 4px solid #dbeafe;
    border-top: 4px solid #3b82f6;
    border-radius: 50%;
    animation: spin 1s linear infinite;
}

.loading-text {
    color: #3b82f6;
    font-weight: 700;
    font-size: 16px;
    margin: 0;
}

@keyframes spin {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
}

@keyframes fadeIn {
    from { opacity: 0; }
    to { opacity: 1; }
}

/* 결과 모달 스타일 */
.result-modal-container {
  background: white;
  border-radius: 16px;
  width: 360px;
  max-width: 90vw;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
  animation: modalPop 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
  overflow: hidden;
}

@keyframes modalPop {
  0% {
    opacity: 0;
    transform: scale(0.8) translateY(30px);
  }
  100% {
    opacity: 1;
    transform: scale(1) translateY(0);
  }
}

.result-modal-content {
  padding: 40px 32px 32px;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.result-icon-wrapper {
  margin-bottom: 20px;
}

.result-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.result-icon.success {
  background-color: #DCFCE7;
  color: #16A34A;
}

.result-icon.error {
  background-color: #FEE2E2;
  color: #DC2626;
}

.result-title {
  font-size: 22px;
  font-weight: 800;
  color: #1F2937;
  margin-bottom: 8px;
  text-align: center;
}

.result-message {
  font-size: 13px;
  color: #6B7280;
  text-align: center;
  margin-bottom: 28px;
  line-height: 1.5;
}

.result-summary-container {
  width: 100%;
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 24px;
}

.result-summary-item {
  background: white;
  border: 2px solid #E5E7EB;
  border-radius: 12px;
  padding: 16px 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.summary-label {
  font-size: 14px;
  font-weight: 600;
  color: #374151;
}

.summary-value-wrapper {
  display: flex;
  align-items: baseline;
  gap: 4px;
}

.summary-value {
  font-size: 28px;
  font-weight: 900;
  line-height: 1;
}

.summary-value.blue {
  color: #3B82F6;
}

.summary-value.gray {
  color: #9CA3AF;
}

.summary-unit {
  font-size: 14px;
  font-weight: 600;
  color: #6B7280;
}

.result-confirm-btn {
  width: 100%;
  padding: 14px;
  background-color: #3B82F6;
  color: white;
  border: none;
  border-radius: 12px;
  font-size: 15px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.2s ease;
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
}

.result-confirm-btn:hover {
  background-color: #2563EB;
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(59, 130, 246, 0.4);
}

.result-confirm-btn:active {
  transform: translateY(0);
}
</style>