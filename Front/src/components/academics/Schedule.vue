<!-- // ---------------------------------------------------------
// 📌 Schedule.vue — SSAFY 학생 일정 관리 컴포넌트
//
// 기능 요약:
// - 학생 개인 일정 조회 / 추가 / 수정 / 삭제(CRUD)
// - 달력(Calendar) UI 렌더링
// - 일정 카테고리별 색상 & UI 스타일 적용
// - 일정 모달(추가/수정) 폼 핸들링
// --------------------------------------------------------- -->

<script setup lang="ts">
import { ref, computed, onMounted } from "vue" // Vue 기능: ref, computed, onMounted 사용 (상태관리 + 계산된 값 + 초기 로드)
import { useAuth } from '../../stores/auth' // Pinia 인증 스토어 — 로그인한 학생 정보(student_id) 사용
import api from '../../api' // Axios 래퍼(api) — 일정 관련 API 요청 처리
import { Plus, Calendar as CalendarIcon, Bell, X, Edit, Trash2, ChevronLeft, ChevronRight, ChevronsLeft, ChevronsRight } from "lucide-vue-next"
// UI 아이콘: 일정, 편집, 삭제, 달 이동 등


// 일정 데이터 타입 정의
interface ScheduleItem {
  schedule_id?: number
  title: string
  description?: string
  category: string
  start_date: string
  end_date: string
  reminder: boolean
}


// Props - 부모 컴포넌트에서 전달받은 userData(학생 정보)
const props = defineProps<{
  userData: any
}>()

// 로그인된 사용자 정보 가져오기
const { currentUser } = useAuth()


// 일정 관련 상태 변수
const schedules = ref<ScheduleItem[]>([]) // 일정 전체 목록
const loading = ref(false) // 데이터 로딩 여부
const showModal = ref(false) // 일정 추가/수정 모달 표시
const isEditMode = ref(false) // 현재 모달이 수정 모드인지 여부
const editingId = ref<number | null>(null) // 수정할 일정 ID 저장

// 페이지네이션 상태
const currentPage = ref(1)
const itemsPerPage = 5

// 페이지네이션 적용된 일정 목록
// 페이지네이션 적용된 일정 목록 (최신 등록순 정렬)
const paginatedSchedules = computed(() => {
  // ID 기준 내림차순 정렬 (최신글이 먼저 오도록)
  const sorted = [...schedules.value].sort((a, b) => (b.schedule_id || 0) - (a.schedule_id || 0))
  
  const start = (currentPage.value - 1) * itemsPerPage
  const end = start + itemsPerPage
  return sorted.slice(start, end)
})

// 전체 페이지 수
const totalPages = computed(() => {
  return Math.ceil(schedules.value.length / itemsPerPage) || 1
})

// 표시할 페이지 번호 목록 (최대 5개)
const visiblePages = computed(() => {
  const maxVisible = 5
  const total = totalPages.value
  const current = currentPage.value
  
  if (total <= maxVisible) {
    return Array.from({ length: total }, (_, i) => i + 1)
  }
  
  let start = Math.max(1, current - Math.floor(maxVisible / 2))
  let end = start + maxVisible - 1
  
  if (end > total) {
    end = total
    start = Math.max(1, end - maxVisible + 1)
  }
  
  return Array.from({ length: end - start + 1 }, (_, i) => start + i)
})

// 모달에서 사용하는 일정 입력 폼 기본값
const newSchedule = ref<Partial<ScheduleItem>>({
  title: "",
  description: "",
  category: "",
  start_date: "",
  end_date: "",
  reminder: false,
})

// 직접 입력 카테고리 상태
const customCategory = ref('')
const defaultCategories = ['수업', '발표', '상담', '회의', '평가', '과제', '일정']
const userCategories = ref<string[]>([])
const showCategoryManager = ref(false)
const newCategoryInput = ref('')

// 로컬 스토리지 키 (학생별 구분)
const getStorageKey = () => `ssafy_categories_${currentUser.value?.student_id || 'guest'}`

// 카테고리 로드/저장
const loadUserCategories = () => {
  const saved = localStorage.getItem(getStorageKey())
  if (saved) {
    try {
      userCategories.value = JSON.parse(saved)
    } catch (e) {
      console.error('Failed to parse categories', e)
    }
  } else {
    // 초기값 설정
    userCategories.value = [...defaultCategories]
  }
}

const saveUserCategories = () => {
  localStorage.setItem(getStorageKey(), JSON.stringify(userCategories.value))
}

// 전체 카테고리 목록 (사용자 정의 목록 + 현재 데이터에 존재하는 것)
const allCategories = computed(() => {
  const fromSchedules = schedules.value.map(s => s.category)
  const combined = [...userCategories.value, ...fromSchedules]
  return [...new Set(combined)].filter(Boolean)
})

// 카테고리 추가/삭제
const addUserCategory = (cat: string) => {
  const trimmed = cat.trim()
  if (trimmed && !allCategories.value.includes(trimmed)) {
    userCategories.value.push(trimmed)
    saveUserCategories()
  }
}

const removeUserCategory = (cat: string) => {
  userCategories.value = userCategories.value.filter(c => c !== cat)
  saveUserCategories()
}

// 일정 목록 로드 불러오기 (GET) -> /students/{id}/schedules/ 요청하여 일정 전체 가져오기 (로그인된 학생의 일정 전체를 가져오는 함수)
const loadSchedules = async () => {
  if (!currentUser.value?.student_id) return
  
  loading.value = true
  try {
    const response = await api.get(`/students/${currentUser.value.student_id}/schedules/`)
    schedules.value = response.data
  } catch (error) {
    console.error('Failed to load schedules:', error)
  } finally {
    loading.value = false
  }
}


// 일정 수정 모달 열기 -> 기존 일정 정보를 입력폼(newSchedule)에 복사 (일정 내용을 입력폼에 채워 넣어 수정 가능한 상태로 만듦)
const openEditModal = (schedule: ScheduleItem) => {
  isEditMode.value = true
  editingId.value = schedule.schedule_id!

  // 기존 데이터를 newSchedule에 할당 -> 수정 폼에 자동으로 반영됨
  if (allCategories.value.includes(schedule.category)) {
    newSchedule.value.category = schedule.category
    customCategory.value = ''
  } else {
    newSchedule.value.category = 'custom'
    customCategory.value = schedule.category
  }

  newSchedule.value = {
    ...newSchedule.value,
    title: schedule.title,
    description: schedule.description || '',
    start_date: schedule.start_date.split('T')[0], // 날짜만 추출
    end_date: schedule.end_date.split('T')[0],
    reminder: schedule.reminder,
  }
  showModal.value = true
}


// 일정 추가 모달 열기 -> 입력 폼 초기화 후 모달 표시 (입력폼 초기화 후 신규 일정 작성 준비)
const openCreateModal = () => {
  isEditMode.value = false
  editingId.value = null

  // 폼 초기화
  newSchedule.value = {
    title: "",
    description: "",
    category: "",
    start_date: "",
    end_date: "",
    reminder: false,
  }
  customCategory.value = ''
  showModal.value = true
}


// 일정 저장 처리 (POST / PUT) -> isEditMode에 따라 신규 or 수정 API 호출 (신규 일정 생성 또는 기존 일정 수정)
const handleAddSchedule = async () => {
  // 필수 입력 검증
  if (!newSchedule.value.title || !newSchedule.value.start_date || !newSchedule.value.end_date) {
    alert("제목과 날짜를 입력해주세요.")
    return
  }

  if (!currentUser.value?.student_id) return

  try {
    const finalCategory = newSchedule.value.category === 'custom' 
      ? customCategory.value.trim() 
      : newSchedule.value.category

    if (!finalCategory) {
      alert("카테고리를 선택하거나 입력해주세요.")
      return
    }

    // 직접 입력한 경우 사용자 카테고리에 추가
    if (newSchedule.value.category === 'custom') {
      addUserCategory(finalCategory)
    }

    if (isEditMode.value && editingId.value) {
      // --- 일정 수정 ---
      await api.put(`/schedules/${editingId.value}/`, {
        title: newSchedule.value.title,
        description: newSchedule.value.description || '',
        category: finalCategory,
        start_date: newSchedule.value.start_date + 'T09:00:00',
        end_date: newSchedule.value.end_date + 'T18:00:00',
        reminder: !!newSchedule.value.reminder,
        student: currentUser.value.student_id
      })
      alert('일정이 수정되었습니다!')
    } else {
      // --- 일정 추가 ---
      await api.post(`/students/${currentUser.value.student_id}/schedules/`, {
        title: newSchedule.value.title,
        description: newSchedule.value.description || '',
        category: finalCategory,
        start_date: newSchedule.value.start_date + 'T09:00:00',
        end_date: newSchedule.value.end_date + 'T18:00:00',
        reminder: !!newSchedule.value.reminder,
        created_by: 'student'
      })
      alert('일정이 추가되었습니다!')
    }

    // 저장 후 폼 리셋 + 재로딩
    showModal.value = false
    newSchedule.value = { title: "", description: "", category: "", start_date: "", end_date: "", reminder: false }
    customCategory.value = ''
    await loadSchedules()
  } catch (error) {
    console.error('Failed to save schedule:', error)
    alert('일정 저장 실패')
  }
}


// 일정 삭제 (DELETE)
const handleDeleteSchedule = async (id: number) => {
  if (!confirm('이 일정을 삭제하시겠습니까?')) return
  
  try {
    await api.delete(`/schedules/${id}/`)
    await loadSchedules()
    alert('일정이 삭제되었습니다!')
  } catch (error) {
    console.error('Failed to delete schedule:', error)
    alert('일정 삭제 실패')
  }
}


// UI — 카테고리 색상 지정 함수 (일정 카테고리에 따라 달력/목록에 표시되는 색상 결정)
// [Modified] Tailwind JIT 모드에서 동적 클래스 생성이 불안정하여 인라인 스타일로 변경
const getCategoryStyle = (category: string) => {
  // 1. 기본 카테고리 색상 매핑 (Hex Code)
  const predefined: Record<string, { backgroundColor: string, color: string }> = {
    수업: { backgroundColor: '#dbeafe', color: '#1d4ed8' },   // blue-100, blue-700
    발표: { backgroundColor: '#f3e8ff', color: '#7e22ce' }, // purple-100, purple-700
    상담: { backgroundColor: '#dcfce7', color: '#15803d' },  // green-100, green-700
    회의: { backgroundColor: '#fef9c3', color: '#a16207' }, // yellow-100, yellow-700
    평가: { backgroundColor: '#fee2e2', color: '#b91c1c' },    // red-100, red-700
    과제: { backgroundColor: '#ffedd5', color: '#c2410c' }, // orange-100, orange-700
    일정: { backgroundColor: '#e0e7ff', color: '#4338ca' }, // indigo-100, indigo-700
  }

  if (category && predefined[category]) return predefined[category]

  // 2. 사용자 정의 카테고리용 파스텔톤 팔레트
  const palettes = [
    { backgroundColor: '#fce7f3', color: '#be185d' }, // pink
    { backgroundColor: '#ccfbf1', color: '#0f766e' }, // teal
    { backgroundColor: '#cffafe', color: '#0e7490' }, // cyan
    { backgroundColor: '#bfdbfe', color: '#1e40af' }, // blue-200
    { backgroundColor: '#bbf7d0', color: '#166534' }, // green-200
    { backgroundColor: '#fef08a', color: '#854d0e' }, // yellow-200
    { backgroundColor: '#e9d5ff', color: '#6b21a8' }, // purple-200
    { backgroundColor: '#c7d2fe', color: '#3730a3' }, // indigo-200
    { backgroundColor: '#fecaca', color: '#991b1b' }, // red-200
    { backgroundColor: '#fed7aa', color: '#9a3412' }, // orange-200
  ]
  
  // 3. 해싱을 통한 일관된 색상 선택
  let hash = 0
  const target = category || ''
  for (let i = 0; i < target.length; i++) {
    hash = target.charCodeAt(i) + ((hash << 5) - hash)
  }
  
  return palettes[Math.abs(hash) % palettes.length]
}


// 달력(Date) UI 상태 — 현재 선택된 월/연도 -> 현재 보고 있는 연/월, 이전 달 / 다음 달 이동
const currentDate = ref(new Date())
const currentYear = computed(() => currentDate.value.getFullYear())
const currentMonth = computed(() => currentDate.value.getMonth())

const prevMonth = () => {
  currentDate.value = new Date(currentDate.value.getFullYear(), currentDate.value.getMonth() - 1, 1)
}

const nextMonth = () => {
  currentDate.value = new Date(currentDate.value.getFullYear(), currentDate.value.getMonth() + 1, 1)
}


// 날짜를 YYYY-MM-DD 기준 Date 객체로 변환 (timezone 무시)
const toDateOnly = (isoOrDate: string) => {
  const d = isoOrDate.split('T')[0]
  const [y, m, day] = d.split('-').map(Number)
  return new Date(y, m - 1, day)
}

// 달력 날짜(42칸) 계산 -> 이전달 패딩, 현재달 날짜 + 일정 매핑, 다음달 패딩
const calendarDays = computed(() => {
  const year = currentYear.value
  const month = currentMonth.value
  
  const firstDay = new Date(year, month, 1).getDay()
  const lastDate = new Date(year, month + 1, 0).getDate()
  
  const days = []
  
  // Previous month padding
  for (let i = 0; i < firstDay; i++) {
    days.push({ number: '', valid: false, hasSchedule: false })
  }
  
  // Current month days
  for (let i = 1; i <= lastDate; i++) {
    const daySchedules = schedules.value.filter(s => {
      const start = toDateOnly(s.start_date)
      const end = toDateOnly(s.end_date)
      const current = new Date(year, month, i)

      return current >= start && current <= end
    })
    
    days.push({
      number: i,
      valid: true,
      schedules: daySchedules
    })
  }
  
  // Next month padding (to fill 42 cells for consistent height)
  const remaining = 42 - days.length
  for (let i = 0; i < remaining; i++) {
    days.push({ number: '', valid: false, schedules: [] })
  }
  
  return days
})


// 컴포넌트 로드 시 일정 목록 자동 불러오기
onMounted(() => {
  loadSchedules()
  loadUserCategories()
})
</script>

<template>
  <div class="page-wrapper">
    <div class="content-container">
      
      <!-- Header Section -->
      <div class="header-section">
        <h2 class="text-2xl font-bold text-gray-800">일정 관리</h2>
        <p class="text-sm text-gray-400 mt-1">SSAFY Student Schedule Tracker</p>
      </div>

      <!-- 1. Calendar Dashboard (Assistant Bubble) -->
      <div class="message-item assistant">
        <div class="message-bubble assistant w-full">
          <div class="flex items-center justify-between mb-4">
            <span class="text-xs font-bold text-gray-400 uppercase tracking-wider">SCHEDULE CALENDAR</span>
            <button 
              @click="openCreateModal"
              class="schedule-add-btn">
              <Plus size="16" />
              일정 추가
            </button>
          </div>

          <div class="bg-white rounded-2xl border border-gray-100 p-4 shadow-sm">
            <div class="flex items-center justify-center gap-6 mb-6">
              <button @click="prevMonth" class="p-2 hover:bg-gray-50 rounded-xl transition text-gray-400 hover:text-blue-500">
                <ChevronLeft size="20" />
              </button>
              <h3 class="text-lg font-bold text-gray-800 min-w-[140px] text-center">
                {{ currentYear }}년 {{ currentMonth + 1 }}월
              </h3>
              <button @click="nextMonth" class="p-2 hover:bg-gray-50 rounded-xl transition text-gray-400 hover:text-blue-500">
                <ChevronRight size="20" />
              </button>
            </div>

            <div class="grid grid-cols-7 gap-2">
              <div v-for="d in ['일','월','화','수','목','금','토']" :key="d" 
                class="text-[10px] font-bold text-gray-400 uppercase tracking-tighter pb-2 text-center">
                {{ d }}
              </div>

              <div
                v-for="(d,i) in calendarDays"
                :key="i"
                class="aspect-square rounded-xl border flex flex-col items-start justify-start p-2 text-[10px] transition-all relative group"
                :class="[
                  d.valid ? 'bg-white border-gray-100 hover:border-blue-200 hover:shadow-md hover:-translate-y-0.5' : 'bg-gray-50/30 border-transparent opacity-30',
                  (d.schedules && d.schedules.length > 0 && d.valid) ? 'calendar-cell-with-schedule bg-blue-50/20' : ''
                ]"
              >
                <span v-if="d.valid" class="font-bold" :class="[
                  (i % 7 === 0) ? 'text-red-400' : (i % 7 === 6) ? 'text-blue-400' : 'text-gray-400'
                ]">{{ d.number }}</span>
                
                <div v-if="d.valid && d.schedules" class="space-y-0.5 mt-1 overflow-hidden" style="margin-left: -8px; margin-right: -8px; width: calc(100% + 16px);">
                  <div 
                    v-for="schedule in d.schedules.slice(0, 2)" 
                    :key="schedule.schedule_id"
                    @click.stop="openEditModal(schedule)"
                    class="w-full truncate py-0.5 rounded-md text-[8px] font-medium leading-tight shadow-sm text-center cursor-pointer hover:opacity-80 transition-opacity"
                    style="padding-left: 8px; padding-right: 8px;"
                    :style="getCategoryStyle(schedule.category)"
                  >
                    {{ schedule.title }}
                  </div>
                  <div v-if="d.schedules.length > 2" class="text-[8px] text-gray-300 font-bold" style="padding-left: 8px;">
                    +{{ d.schedules.length - 2 }}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 2. Schedule List (Assistant Bubble) -->
      <div class="message-item assistant">
        <div class="message-bubble assistant highlight-bubble w-full">
          <span class="text-xs font-bold text-blue-400 mb-4 block uppercase tracking-wider">UPCOMING SCHEDULES</span>
          
          <div v-if="loading" class="py-10 text-center">
            <div class="inline-block animate-spin rounded-full h-6 w-6 border-2 border-blue-500 border-t-transparent"></div>
            <p class="text-xs text-gray-400 mt-2">일정을 불러오는 중...</p>
          </div>
          
          <div v-else-if="schedules.length === 0" class="py-10 text-center bg-white/50 rounded-2xl border border-blue-100/50">
            <CalendarIcon size="32" class="mx-auto text-blue-200 mb-2" />
            <p class="text-sm text-gray-400">등록된 일정이 없습니다.</p>
          </div>

          <div v-else>
            <div v-for="item in paginatedSchedules" :key="item.schedule_id" 
              class="bg-white p-4 rounded-2xl border border-gray-100 shadow-sm hover:shadow-md transition-all group mb-3 last:mb-0">
              <div class="flex items-start justify-between">
                <div class="flex-1">
                  <div class="flex items-center gap-2 mb-3">
                    <span class="px-2 py-0.5 rounded-full text-[10px] font-bold" :style="getCategoryStyle(item.category)">
                      {{ item.category }}
                    </span>
                    <h4 class="font-bold text-gray-800">{{ item.title }}</h4>
                    <Bell v-if="item.reminder" size="14" class="text-orange-400 animate-pulse" />
                  </div>
                  
                  <p v-if="item.description" class="text-xs text-gray-500 mb-3 line-clamp-2 leading-relaxed">
                    {{ item.description }}
                  </p>
                  
                  <div class="flex items-center gap-3 text-[10px] text-gray-400 font-medium">
                    <div class="flex items-center gap-1">
                      <CalendarIcon size="12" />
                      {{ item.start_date?.split('T')[0] }} 
                      <span v-if="item.end_date?.split('T')[0] !== item.start_date?.split('T')[0]">
                        ~ {{ item.end_date?.split('T')[0] }}
                      </span>
                    </div>
                  </div>
                </div>

                <div class="flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                  <button 
                    @click="openEditModal(item)"
                    class="p-2 text-gray-400 hover:text-blue-500 hover:bg-blue-50 rounded-xl transition">
                    <Edit size="16" />
                  </button>
                  <button 
                    @click="handleDeleteSchedule(item.schedule_id!)"
                    class="p-2 text-gray-400 hover:text-red-500 hover:bg-red-50 rounded-xl transition">
                    <Trash2 size="16" />
                  </button>
                </div>
              </div>
            </div>

            <!-- Pagination Controls -->
            <div v-if="totalPages > 1 && !loading && schedules.length > 0" class="mt-8 pt-4 border-t border-gray-100 flex justify-center items-center gap-2">
              <button @click="currentPage = 1" :disabled="currentPage === 1" class="pagination-nav-btn" :class="currentPage === 1 ? 'disabled' : ''">
                <ChevronsLeft size="16" />
              </button>
              <button @click="currentPage--" :disabled="currentPage === 1" class="pagination-nav-btn" :class="currentPage === 1 ? 'disabled' : ''">
                <ChevronLeft size="16" />
              </button>
              <div class="flex items-center gap-2">
                <button v-for="page in visiblePages" :key="page" @click="currentPage = page" class="pagination-page-btn" :class="currentPage === page ? 'active' : ''">
                  {{ page }}
                </button>
              </div>
              <button @click="currentPage++" :disabled="currentPage === totalPages" class="pagination-nav-btn" :class="currentPage === totalPages ? 'disabled' : ''">
                <ChevronRight size="16" />
              </button>
              <button @click="currentPage = totalPages" :disabled="currentPage === totalPages" class="pagination-nav-btn" :class="currentPage === totalPages ? 'disabled' : ''">
                <ChevronsRight size="16" />
              </button>
            </div>
          </div>
        </div>
      </div>

    </div>

    <!-- Modal -->
    <div v-if="showModal" class="fixed inset-0 bg-black/30 backdrop-blur-sm flex items-center justify-center z-50 p-4">
      <div class="bg-white rounded-2xl shadow-xl w-full max-w-md animate-fade-in-up overflow-hidden">
        <div class="px-6 py-4 border-b border-gray-100 flex justify-between items-center bg-gray-50/50">
          <h3 class="font-bold text-gray-800">{{ isEditMode ? '일정 수정' : '일정 추가' }}</h3>
          <button @click="showModal = false" class="text-gray-400 hover:text-gray-600">
            <X size="20" />
          </button>
        </div>
        <!-- Modal Body -->
        <div class="p-6 flex flex-col gap-6">
          <!-- 섹션 1: 일정 제목 -->
          <div class="flex flex-col gap-3">
            <label class="text-xs font-bold text-gray-500 ml-1">일정 제목</label>
            <input 
              v-model="newSchedule.title" 
              type="text" 
              placeholder="무엇을 해야 하나요?"
              class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm"
            />
          </div>

          <!-- 섹션 2: 설명 -->
          <div class="flex flex-col gap-3">
            <label class="text-xs font-bold text-gray-500 ml-1">설명 (선택)</label>
            <textarea 
              v-model="newSchedule.description" 
              placeholder="상세 내용을 입력하세요"
              rows="3"
              class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm resize-none"
            ></textarea>
          </div>

          <!-- 섹션 3: 카테고리 -->
          <div class="flex flex-col gap-3">
            <div class="flex items-center justify-between ml-1">
              <label class="text-xs font-bold text-gray-500">카테고리</label>
              <button 
                @click="showCategoryManager = !showCategoryManager"
                class="text-xs font-bold text-blue-500 hover:text-blue-600 transition-colors">
                {{ showCategoryManager ? '닫기' : '카테고리 관리' }}
              </button>
            </div>

            <!-- Category Manager UI -->
            <div v-if="showCategoryManager" class="bg-gray-50/50 p-4 rounded-2xl border border-gray-200 space-y-4 animate-fade-in-up shadow-inner">
              <div class="flex flex-wrap gap-2.5">
                <div v-for="cat in allCategories" :key="cat" 
                  class="flex items-center gap-2 px-3 py-1.5 bg-white border border-gray-100 rounded-xl text-xs font-bold text-gray-600 shadow-sm hover:shadow-md transition-all group">
                  {{ cat }}
                  <button 
                    @click="removeUserCategory(cat)"
                    class="text-gray-300 hover:text-red-500 transition-colors">
                    <X size="12" />
                  </button>
                </div>
              </div>
              <div class="flex gap-3 items-stretch">
                <input v-model="newCategoryInput" 
                  @keyup.enter="() => { addUserCategory(newCategoryInput); newCategoryInput = '' }"
                  placeholder="새 카테고리 추가"
                  class="w-[65%] px-4 py-3 bg-white border border-gray-200 rounded-xl text-xs focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm" />
                <button @click="() => { addUserCategory(newCategoryInput); newCategoryInput = '' }"
                  class="flex-1 rounded-xl text-xs font-bold transition-all shadow-lg active:scale-95 flex items-center justify-center whitespace-nowrap px-6"
                  style="background-color: #3b82f6; color: white; box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);">
                  추가
                </button>
              </div>
            </div>

            <select v-model="newSchedule.category" 
              class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm appearance-none"
              :class="{ 'text-gray-400': !newSchedule.category }">
              <option disabled value="">카테고리를 선택해주세요</option>
              <option v-for="cat in allCategories" :key="cat" :value="cat">{{ cat }}</option>
              <option value="custom">직접 입력</option>
            </select>
            <input
              v-if="newSchedule.category === 'custom'"
              v-model="customCategory"
              type="text"
              placeholder="카테고리 이름 입력"
              class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm"
            />
          </div>

          <!-- 섹션 4: 날짜 -->
          <div class="grid grid-cols-2 gap-3">
            <div class="flex flex-col gap-3">
              <label class="text-xs font-bold text-gray-500 ml-1">시작일</label>
              <input 
                v-model="newSchedule.start_date" 
                type="date" 
                class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm"
              />
            </div>
            <div class="flex flex-col gap-3">
              <label class="text-xs font-bold text-gray-500 ml-1">종료일</label>
              <input 
                v-model="newSchedule.end_date" 
                type="date" 
                class="w-full px-4 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm"
              />
            </div>
          </div>

          <!-- 섹션 5: 리마인더 & 버튼 -->
          <div class="flex flex-col gap-4">
            <div class="flex items-center gap-3 ml-1">
              <label class="flex items-center gap-2 text-sm font-medium text-gray-600 cursor-pointer">
                <input type="checkbox" v-model="newSchedule.reminder" 
                  class="w-4 h-4 rounded border-gray-300 text-blue-600 focus:ring-blue-500" />
                리마인더 설정
              </label>
            </div>

            <div class="flex gap-3">
              <button 
                @click="showModal = false"
                class="schedule-action-btn cancel">
                취소
              </button>
              <button 
                @click="handleAddSchedule"
                class="schedule-action-btn save">
                {{ isEditMode ? '수정하기' : '추가하기' }}
              </button>
            </div>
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

/* Animation */
@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

.animate-fade-in-up {
    animation: fadeInUp 0.2s ease-out forwards;
}

/* Button Animations */
.schedule-add-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 8px 16px;
    background-color: #eff6ff;
    color: #3b82f6;
    border-radius: 9999px;
    font-size: 13px;
    font-weight: 700;
    transition: all 0.3s ease;
    cursor: pointer;
    border: none;
    white-space: nowrap;
}

.schedule-add-btn:hover {
    font-size: 14px;
    font-weight: 800;
}

.schedule-action-btn {
    flex: 1;
    padding: 12px;
    border-radius: 12px;
    font-size: 14px;
    font-weight: 700;
    transition: all 0.3s ease;
    cursor: pointer;
    border: none;
}

.schedule-action-btn:hover {
    font-size: 15px;
    font-weight: 800;
}

.schedule-action-btn.cancel {
    background-color: #f3f4f6;
    color: #4b5563;
}

.schedule-action-btn.cancel:hover {
    background-color: #e5e7eb;
}

.schedule-action-btn.save {
    background-color: #3b82f6;
    color: white;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
}

.schedule-action-btn.save:hover {
    background-color: #2563eb;
    box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
}

/* Custom Scrollbar for list line-clamp */
.line-clamp-2 {
  display: -webkit-box;
  line-clamp: 2;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

/* Force Hover Effect for Calendar Cells */
.calendar-cell-with-schedule {
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
}

.calendar-cell-with-schedule:hover {
  transform: scale(1.05) !important;
  background-color: #f3f4f6 !important; /* gray-100 */
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05) !important; /* shadow-lg */
  z-index: 50 !important;
  border-color: #9ca3af !important; /* gray-400 */
}

/* Pagination Styles copied from Community.vue */
.pagination-nav-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 40px;
    height: 40px;
    padding: 8px;
    background-color: #eff6ff;
    color: #3b82f6;
    border-radius: 9999px;
    font-size: 14px;
    font-weight: 700;
    transition: all 0.3s ease;
    cursor: pointer;
    border: none;
}

.pagination-nav-btn:hover:not(.disabled) {
    background-color: #dbeafe;
    transform: scale(1.05);
}

.pagination-nav-btn.disabled {
    background-color: #eff6ff;
    color: #3b82f6;
    cursor: not-allowed;
    pointer-events: none;
}

.pagination-page-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    min-width: 40px;
    height: 40px;
    padding: 8px 12px;
    background-color: #eff6ff;
    color: #3b82f6;
    border-radius: 9999px;
    font-size: 14px;
    font-weight: 700;
    transition: all 0.3s ease;
    cursor: pointer;
    border: none;
}

.pagination-page-btn:hover:not(.active) {
    background-color: #dbeafe;
    transform: scale(1.05);
}

.pagination-page-btn.active {
    background-color: #3b82f6;
    color: white;
    box-shadow: 0 4px 6px -1px rgba(59, 130, 246, 0.3);
    transform: scale(1.1);
}
</style>

