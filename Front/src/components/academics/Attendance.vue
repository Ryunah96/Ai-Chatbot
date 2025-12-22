<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useAuth } from '../../stores/auth'
import api from '../../api'
import { TrendingUp, CheckCircle, Clock, XCircle, AlertTriangle, Info, Plus, X, Edit, Pencil, Trash2, Camera, Upload, ChevronLeft, ChevronRight } from "lucide-vue-next"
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

// 캘린더 관련 상태
const currentMonth = ref(new Date().toISOString().substring(0, 7)) // YYYY-MM
const calendarDays = ref([]) // 캘린더에 표시할 날짜 배열
const monthlyStats = ref({
  totalDays: 0,
  attendance: 0,
  late: 0,
  earlyLeave: 0,
  absent: 0,
  excused: 0
})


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

// OCR 관련 상태
const showOcrModal = ref(false) // OCR 모달 표시 여부
const selectedImage = ref(null) // 선택된 이미지 파일
const imagePreview = ref('') // 이미지 미리보기 URL
const isProcessing = ref(false) // OCR 처리 중 여부
const ocrResult = ref(null) // OCR 결과 데이터
const showOcrPreview = ref(false) // OCR 결과 미리보기 표시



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
    
    // Generate calendar and calculate monthly stats
    generateCalendar()
    calculateMonthlyStats()
  } catch (error) {
    console.error('Failed to load attendance:', error)
  } finally {
    loading.value = false
  }
}

// 캘린더 생성 함수
const generateCalendar = () => {
  const [year, month] = currentMonth.value.split('-').map(Number)
  const firstDay = new Date(year, month - 1, 1)
  const lastDay = new Date(year, month, 0)
  
  // 시작 요일 (0 = 일요일, 1 = 월요일, ..., 5 = 금요일, 6 = 토요일)
  const firstDayOfWeek = firstDay.getDay()
  
  const days = []
  
  // 첫 주의 공백 처리 (Mon-Fri 기준)
  // firstDayOfWeek: 0(Sun) -> 1(Mon)로 간주해서 빈칸 0개 (또는 5개?)
  // 1(Mon): 0개, 2(Tue): 1개, 3(Wed): 2개, 4(Thu): 3개, 5(Fri): 4개
  // 0(Sun), 6(Sat)은 월요일 시작 전의 공백에 영향 안 줌
  let paddingCount = 0
  if (firstDayOfWeek >= 1 && firstDayOfWeek <= 5) {
    paddingCount = firstDayOfWeek - 1
  } else if (firstDayOfWeek === 0) {
    // 일요일로 시작하면 월요일부터 시작하므로 공백 없음 (혹은 금요일까지 빈칸?)
    // 보통 일요일은 무시되므로 다음주 월요일 시작
    paddingCount = 0 
  } else if (firstDayOfWeek === 6) {
    paddingCount = 0
  }
  
  for (let i = 0; i < paddingCount; i++) {
    days.push({ date: null, isCurrentMonth: false })
  }
  
  // 현재 달 날짜 중 월~금만 채우기
  for (let day = 1; day <= lastDay.getDate(); day++) {
    const dateObj = new Date(year, month - 1, day)
    const dayOfWeek = dateObj.getDay()
    
    // 월(1) ~ 금(5)인 경우만 추가
    if (dayOfWeek >= 1 && dayOfWeek <= 5) {
      days.push({
        date: `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`,
        isCurrentMonth: true
      })
    }
  }
  
  calendarDays.value = days
}

// 특정 날짜의 출결 기록 반환
const getRecordForDate = (date: string) => {
  return records.value.find((r: any) => r.date === date)
}

// 월별 통계 계산
const calculateMonthlyStats = () => {
  const [year, month] = currentMonth.value.split('-').map(Number)
  
  // 현재 월의 기록 중 유효한 기록만 필터링 (수업일수 계산용)
  const monthRecords = records.value.filter((r: any) => {
    return r.date.startsWith(currentMonth.value) && r.status && r.status !== '-'
  })
  
  monthlyStats.value = {
    totalDays: monthRecords.length,
    attendance: monthRecords.filter((r: any) => r.status === '출석').length,
    late: monthRecords.filter((r: any) => r.status === '지각').length,
    earlyLeave: monthRecords.filter((r: any) => r.status === '조퇴').length,
    absent: monthRecords.filter((r: any) => r.status === '결석').length,
    excused: monthRecords.filter((r: any) => r.status === '인정결석').length
  }
}

// 월 변경
const changeMonth = (offset: number) => {
  const [year, month] = currentMonth.value.split('-').map(Number)
  const newDate = new Date(year, month - 1 + offset, 1)
  currentMonth.value = `${newDate.getFullYear()}-${String(newDate.getMonth() + 1).padStart(2, '0')}`
  generateCalendar()
  calculateMonthlyStats()
}

// 월별 출석률 계산
const monthlyAttendanceRate = computed(() => {
  const stats = monthlyStats.value
  const total = stats.totalDays
  if (total === 0) return 0
  
  // 출석, 지각, 조퇴, 인정결석을 모두 포함하여 출석률 계산
  const attendedCount = stats.attendance + stats.late + stats.earlyLeave + stats.excused
  return Math.round((attendedCount / total) * 100)
})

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

// 특정 날짜 지정을 위한 생성 모달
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

// OCR 이미지 업로드 모달 열기
const openOcrModal = () => {
  showOcrModal.value = true
  selectedImage.value = null
  imagePreview.value = ''
  ocrResult.value = null
  showOcrPreview.value = false
}

// 이미지 리사이징 함수 (OCR Payload 크기 줄이기 위함)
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
        }, 'image/jpeg', 0.85); // 85% 품질의 JPEG로 압축
      };
      img.onerror = () => reject('Image load error');
      img.src = e.target?.result as string;
    };
    reader.onerror = () => reject('FileReader error');
    reader.readAsDataURL(file);
  });
};

// 이미지 파일 선택 핸들러
const handleImageSelect = async (event: Event) => {
  const target = event.target as HTMLInputElement
  if (target.files && target.files[0]) {
    const file = target.files[0]
    
    // 파일 형식 검증
    if (!['image/png', 'image/jpeg', 'image/jpg'].includes(file.type)) {
      alert('지원하지 않는 파일 형식입니다. (PNG, JPG만 가능)')
      return
    }

    try {
      isProcessing.value = true
      // 이미지 리사이징 및 압축 (413 Entity Too Large 방지)
      const resizedBlob = await resizeImage(file)
      const resizedFile = new File([resizedBlob], file.name.replace(/\.[^/.]+$/, "") + ".jpg", { type: 'image/jpeg' })
      selectedImage.value = resizedFile
      
      // 이미지 미리보기 생성
      const reader = new FileReader()
      reader.onload = (e) => {
        imagePreview.value = e.target?.result as string
      }
      reader.readAsDataURL(resizedFile)
    } catch (error) {
      console.error('Image processing failed:', error)
      alert('이미지 처리 중 오류가 발생했습니다.')
    } finally {
      isProcessing.value = false
    }
  }
}

// OCR 처리 실행
const processOcr = async () => {
  if (!selectedImage.value) {
    alert('이미지를 선택해주세요.')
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
      
      // 성공 메시지
      const created = response.data.created_count
      const skipped = response.data.skipped_count
      alert(`OCR 처리 완료!\n생성: ${created}개\n중복 건너뜀: ${skipped}개`)
      
      // 데이터 새로고침
      await loadAttendanceData()
      
      // 모달 닫기
      showOcrModal.value = false
    } else {
      alert('OCR 처리 실패: ' + (response.data.error || '알 수 없는 오류'))
    }
  } catch (error: any) {
    console.error('OCR 처리 실패:', error)
    alert('OCR 처리 중 오류가 발생했습니다: ' + (error.response?.data?.error || error.message))
  } finally {
    isProcessing.value = false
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
    <!-- OCR Loading Overlay -->
    <div v-if="isProcessing" class="loading-overlay">
      <div class="loading-spinner-container">
        <div class="loading-spinner"></div>
        <p class="loading-text">출결 데이터를 분석 중입니다...</p>
      </div>
    </div>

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

      <!-- 3. Calendar View (Assistant Bubble) -->
      <div class="message-item assistant">
        <div class="message-bubble assistant w-full !p-0 overflow-hidden">
            <!-- Month Navigation Header -->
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
                  <button 
                      @click="openOcrModal"
                      class="attendance-add-btn">
                      <Camera size="14" />
                      캘린더 스캔
                  </button>
                  <button 
                      @click="openCreateModal"
                      class="attendance-add-btn">
                      <Plus size="14" />
                      기록 추가
                  </button>
                </div>
            </div>
            <!-- Monthly Statistics Summary -->
            <div class="p-6 border-b border-gray-100 bg-gradient-to-br from-blue-50 to-purple-50">
              <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                <!-- Left: Attendance Rate Circle -->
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
                <!-- Right: Stats Grid -->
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

            <!-- Simple Lesson Days Header -->
            <div class="px-6 pt-6 pb-4">
                <div class="text-[13px] font-bold text-gray-600 flex items-center gap-2">
                    <div class="w-1 h-3 bg-gray-400 rounded-full"></div>
                    총 수업일수: {{ monthlyStats.totalDays }}일
                </div>
            </div>

            <!-- Calendar Grid -->
            <div class="px-6 pb-8">
              <!-- Weekday Headers -->
              <div class="grid grid-cols-5 border-t border-l border-gray-200">
                <div v-for="day in ['월', '화', '수', '목', '금']" :key="day" 
                     class="text-center text-sm font-medium text-gray-600 py-3 border-r border-b border-gray-200 bg-gray-50">
                  {{ day }}
                </div>
              </div>

              <!-- Calendar Days -->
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
                  <!-- Date Number -->
                  <div v-if="day.date" :class="[
                    'date-number',
                    day.date === new Date().toISOString().split('T')[0] && 'today-number'
                  ]">
                    {{ parseInt(day.date.split('-')[2]) }}
                  </div>
                  
                  <!-- Attendance Info -->
                  <div v-if="day.date && getRecordForDate(day.date)" class="ssafy-attendance-info">
                    <!-- Check if it's an absence (either status is '결석' or times are blank) -->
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

                    <!-- Status Badge -->
                    <div v-if="['조퇴', '지각', '인정결석', '결석'].includes(getRecordForDate(day.date).status) || (getRecordForDate(day.date).status === '결석' || getRecordForDate(day.date).checkIn === '-')" 
                         :class="[
                           'ssafy-status-badge',
                           (getRecordForDate(day.date).status === '결석' || getRecordForDate(day.date).checkIn === '-') ? 'badge-top-left' : 'badge-normal',
                           (getRecordForDate(day.date).status === '조퇴' || getRecordForDate(day.date).status === '지각') && 'badge-pill-orange',
                           getRecordForDate(day.date).status === '인정결석' && 'badge-pill-yellow',
                           (getRecordForDate(day.date).status === '결석' || getRecordForDate(day.date).checkIn === '-') && 'badge-pill-red'
                         ]">
                      {{ (getRecordForDate(day.date).status === '결석' || getRecordForDate(day.date).checkIn === '-') ? '임의결석' : getRecordForDate(day.date).status }}
                    </div>
                  </div>

                  <!-- Action Icon (Visible on hover) -->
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
                    <option>공가</option>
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

    <!-- OCR Upload Modal -->
    <div v-if="showOcrModal" class="fixed inset-0 bg-black/30 backdrop-blur-sm flex items-center justify-center z-50 p-4">
      <div class="bg-white rounded-2xl shadow-xl w-full max-w-2xl max-h-[90vh] overflow-hidden animate-fade-in-up flex flex-col">
        <div class="px-6 py-4 border-b border-gray-100 flex justify-between items-center bg-gray-50/50 flex-shrink-0">
            <h3 class="font-bold text-gray-800">📸 출결 캘린더 스캔</h3>
            <button @click="showOcrModal = false" class="text-gray-400 hover:text-gray-600">
                <X size="20" />
            </button>
        </div>
        
        <div class="p-6 space-y-5 overflow-y-auto flex-1">
            <!-- 이미지 업로드 영역 -->
            <div class="space-y-3">
                <label class="text-xs font-bold text-gray-500 ml-1">출결 캘린더 이미지</label>
                
                <!-- 이미지 업로드 영역 (고정 크기) -->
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

            <!-- 안내 메시지 -->
            <div class="bg-purple-50 border border-purple-200 rounded-xl p-4">
                <p class="text-xs text-purple-700 font-medium">
                    💡 SSAFY 출결 캘린더 스크린샷을 업로드하면 자동으로 출결 데이터를 추출하여 등록합니다.
                </p>
            </div>

            <!-- 버튼 -->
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

.attendance-add-btn:active {
    transform: translateY(0) scale(0.98);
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

.attendance-action-btn.scan-btn:hover {
    background-color: #dbeafe;
}

/* SSAFY Calendar Styles */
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

.ssafy-calendar-cell.other-month {
    background-color: #F3F4F6;
}

.ssafy-calendar-cell.other-month .date-number {
    color: #D1D5DB;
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
    border-radius: 9999px; /* pill shape */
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

@media (max-width: 768px) {
    .ssafy-calendar-cell {
        min-height: 100px;
        padding: 6px;
    }
    
    .ssafy-time-row {
        font-size: 10px;
    }
}

/* OCR Upload Modal Styles */
.ocr-upload-zone {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    width: 100%;
    height: 380px; /* 고정 높이 설정 */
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


/* Loading Overlay & Spinner */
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

</style>
