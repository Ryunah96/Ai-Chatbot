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
import { Plus, Calendar as CalendarIcon, Bell, X, Edit, Trash2, ChevronLeft, ChevronRight } from "lucide-vue-next"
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

// 모달에서 사용하는 일정 입력 폼 기본값
const newSchedule = ref<Partial<ScheduleItem>>({
  title: "",
  description: "",
  category: "수업",
  start_date: "",
  end_date: "",
  reminder: false,
})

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
  newSchedule.value = {
    title: schedule.title,
    description: schedule.description || '',
    category: schedule.category,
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
    category: "수업",
    start_date: "",
    end_date: "",
    reminder: false,
  }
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
    if (isEditMode.value && editingId.value) {
      // --- 일정 수정 ---
      await api.put(`/schedules/${editingId.value}/`, {
        title: newSchedule.value.title,
        description: newSchedule.value.description || '',
        category: newSchedule.value.category,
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
        category: newSchedule.value.category,
        start_date: newSchedule.value.start_date + 'T09:00:00',
        end_date: newSchedule.value.end_date + 'T18:00:00',
        reminder: !!newSchedule.value.reminder,
        created_by: 'student'
      })
      alert('일정이 추가되었습니다!')
    }

    // 저장 후 폼 리셋 + 재로딩
    showModal.value = false
    newSchedule.value = { title: "", description: "", category: "수업", start_date: "", end_date: "", reminder: false }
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
const getCategoryColor = (category: string) => {
  return {
    수업: "bg-blue-100 text-blue-700",
    발표: "bg-purple-100 text-purple-700",
    상담: "bg-green-100 text-green-700",
    회의: "bg-yellow-100 text-yellow-700",
    평가: "bg-red-100 text-red-700",
    과제: "bg-orange-100 text-orange-700",
  }[category] || "bg-gray-100 text-gray-700"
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
})
</script>

<template>
  <div class="max-w-6xl mx-auto pb-10">
    <div class="flex items-center justify-between mb-6">
      <h2 class="text-2xl text-gray-800">일정 관리</h2>
      <button class="flex items-center gap-2 px-4 py-2 bg-[#3396F4] text-white rounded-lg hover:bg-[#1976D2]"
        @click="openCreateModal">
        <Plus size="20" /> 일정 추가
      </button>
    </div>

    <!-- 달력 -->
    <div class="bg-white rounded-xl shadow-lg p-6 mb-6">
      <div class="flex items-center gap-3 mb-6">
        <CalendarIcon class="text-[#3396F4]" size="24" />
        <div class="flex items-center gap-2">
          <button @click="prevMonth" class="p-1 hover:bg-gray-100 rounded-full transition-colors">
            <ChevronLeft size="20" class="text-gray-600" />
          </button>
          <h3 class="text-lg text-gray-800 font-bold min-w-[140px] text-center">
            {{ currentYear }}년 {{ currentMonth + 1 }}월
          </h3>
          <button @click="nextMonth" class="p-1 hover:bg-gray-100 rounded-full transition-colors">
            <ChevronRight size="20" class="text-gray-600" />
          </button>
        </div>
      </div>

      <div class="grid grid-cols-7 gap-3 text-center">
        <div class="text-sm text-gray-600" v-for="d in ['일','월','화','수','목','금','토']" :key="d">{{ d }}</div>

        <div
          v-for="(d,i) in calendarDays"
          :key="i"
          class="aspect-square rounded-lg border flex flex-col items-start justify-start p-1 text-xs overflow-hidden"
          :class="[
            d.valid ? 'bg-white border-gray-200 hover:bg-gray-50' : 'bg-gray-50 border-gray-100',
            d.schedules && d.schedules.length > 0 && 'bg-blue-50 border-blue-200'
          ]"
        >
          <span v-if="d.valid" class="text-gray-700 font-medium ml-1 mt-1 mb-1">{{ d.number }}</span>
          
          <div v-if="d.valid && d.schedules" class="w-full space-y-0.5 px-0.5">
            <div 
              v-for="schedule in d.schedules.slice(0, 3)" 
              :key="schedule.schedule_id"
              class="w-full truncate px-1 py-0.5 rounded text-[10px] leading-tight"
              :class="getCategoryColor(schedule.category)"
            >
              {{ schedule.title }}
            </div>
            <div v-if="d.schedules.length > 3" class="text-[10px] text-gray-400 pl-1">
              +{{ d.schedules.length - 3 }}
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 일정 목록 -->
    <div class="bg-white rounded-xl shadow-lg overflow-hidden">
      <div class="p-4 bg-gray-50 border-b">
        <h3 class="text-lg text-gray-800">일정 목록</h3>
      </div>

      <div v-if="loading" class="p-8 text-center text-gray-500">
        Loading...
      </div>
      <div v-else-if="schedules.length === 0" class="p-8 text-center text-gray-500">
        일정이 없습니다
      </div>
      <div v-else class="divide-y">
        <div v-for="item in schedules" :key="item.schedule_id" class="p-4 hover:bg-gray-50">
          <div class="flex items-start justify-between">
            <div>
              <div class="flex items-center gap-2 mb-1">
                <p class="font-semibold text-gray-700">{{ item.title }}</p>
                <Bell v-if="item.reminder" size="16" class="text-yellow-500" />
              </div>
              <p v-if="item.description" class="text-sm text-gray-600 mb-2">{{ item.description }}</p>
              <div class="flex gap-2 text-sm">
                <span :class="'px-2 py-1 rounded-full text-xs ' + getCategoryColor(item.category)">
                  {{ item.category }}
                </span>
                <span class="flex items-center gap-1 text-gray-600">
                  <CalendarIcon size="14" />
                  {{ item.start_date?.split('T')[0] }} 
                  <span v-if="item.end_date?.split('T')[0] !== item.start_date?.split('T')[0]">
                    ~ {{ item.end_date?.split('T')[0] }}
                  </span>
                </span>
              </div>
            </div>

            <div class="flex gap-2">
              <button 
                @click="openEditModal(item)"
                class="p-2 text-blue-600 hover:bg-blue-50 rounded-lg transition"
                title="수정">
                <Edit size="16" />
              </button>
              <button class="p-2 hover:bg-red-100 rounded-lg" @click="handleDeleteSchedule(item.schedule_id!)">
                <Trash2 size="16" class="text-red-500" />
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 일정 추가/수정 모달 -->
    <div v-if="showModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div class="bg-white rounded-xl shadow-lg p-6 max-w-md w-full">
        <div class="flex justify-between mb-4">
          <h3 class="text-lg font-semibold">{{ isEditMode ? '일정 수정' : '일정 추가' }}</h3>
          <button class="p-1 hover:bg-gray-100 rounded" @click="showModal = false">
            <X size="20" />
          </button>
        </div>

        <div class="space-y-5">
          <input v-model="newSchedule.title" placeholder="일정 제목"
            class="w-full p-2 border rounded-lg focus:ring-[#3396F4] focus:ring-2" />

          <textarea v-model="newSchedule.description" placeholder="설명 (선택)"
            rows="3"
            class="w-full p-2 border rounded-lg focus:ring-[#3396F4] focus:ring-2"></textarea>

          <select v-model="newSchedule.category" class="w-full p-2 border rounded-lg">
            <option value="수업">수업</option>
            <option value="발표">발표</option>
            <option value="상담">상담</option>
            <option value="회의">회의</option>
            <option value="평가">평가</option>
            <option value="과제">과제</option>
          </select>

          <div>
            <label class="block text-sm text-gray-600 mb-1">시작일</label>
            <input type="date" v-model="newSchedule.start_date" class="w-full p-2 border rounded-lg" />
          </div>

          <div>
            <label class="block text-sm text-gray-600 mb-1">종료일</label>
            <input type="date" v-model="newSchedule.end_date" class="w-full p-2 border rounded-lg" />
          </div>

          <label class="flex items-center gap-2 text-sm text-gray-600">
            <input type="checkbox" v-model="newSchedule.reminder" class="w-4 h-4" />
            리마인더 설정
          </label>

          <button @click="handleAddSchedule"
            class="w-full bg-[#3396F4] text-white py-3 rounded-lg hover:bg-[#1976D2]">
            {{ isEditMode ? '수정' : '추가' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
