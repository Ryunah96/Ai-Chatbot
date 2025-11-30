<script setup lang="ts">
import { ref, computed, onMounted } from "vue"
import { useAuth } from '../stores/auth'
import api from '../api'
import { Plus, Calendar as CalendarIcon, Bell, X, Edit, Trash2 } from "lucide-vue-next"

interface ScheduleItem {
  schedule_id?: number
  title: string
  description?: string
  category: string
  start_date: string
  end_date: string
  reminder: boolean
}

const props = defineProps<{
  userData: any
}>()

const { currentUser } = useAuth()

const schedules = ref<ScheduleItem[]>([])
const loading = ref(false)
const showModal = ref(false)
const isEditMode = ref(false)
const editingId = ref<number | null>(null)
const newSchedule = ref<Partial<ScheduleItem>>({
  title: "",
  description: "",
  category: "수업",
  start_date: "",
  end_date: "",
  reminder: false,
})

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

const openEditModal = (schedule: ScheduleItem) => {
  isEditMode.value = true
  editingId.value = schedule.schedule_id!
  newSchedule.value = {
    title: schedule.title,
    description: schedule.description || '',
    category: schedule.category,
    start_date: schedule.start_date.split('T')[0],
    end_date: schedule.end_date.split('T')[0],
    reminder: schedule.reminder,
  }
  showModal.value = true
}

const openCreateModal = () => {
  isEditMode.value = false
  editingId.value = null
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

const handleAddSchedule = async () => {
  if (!newSchedule.value.title || !newSchedule.value.start_date || !newSchedule.value.end_date) {
    alert("제목과 날짜를 입력해주세요.")
    return
  }

  if (!currentUser.value?.student_id) return

  try {
    if (isEditMode.value && editingId.value) {
      // Update existing schedule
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
      // Create new schedule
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

    showModal.value = false
    newSchedule.value = { title: "", description: "", category: "수업", start_date: "", end_date: "", reminder: false }
    await loadSchedules()
  } catch (error) {
    console.error('Failed to save schedule:', error)
    alert('일정 저장 실패')
  }
}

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

const calendarDays = computed(() => {
  return Array.from({ length: 35 }, (_, i) => {
    const day = i - 5 + 1
    return {
      number: day,
      valid: day > 0 && day <= 31,
      hasSchedule: schedules.value.some(s => new Date(s.start_date).getDate() === day)
    }
  })
})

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
        <h3 class="text-lg text-gray-800">2025년 12월</h3>
      </div>

      <div class="grid grid-cols-7 gap-3 text-center">
        <div class="text-sm text-gray-600" v-for="d in ['일','월','화','수','목','금','토']" :key="d">{{ d }}</div>

        <div
          v-for="(d,i) in calendarDays"
          :key="i"
          class="aspect-square rounded-lg border flex items-start justify-start p-2 text-xs"
          :class="[
            d.valid ? 'bg-white border-gray-200 hover:bg-gray-50' : 'bg-gray-50 border-gray-100',
            d.hasSchedule && 'bg-blue-50 border-blue-200'
          ]"
        >
          <span v-if="d.valid" class="text-gray-700">{{ d.number }}</span>
          <span v-if="d.hasSchedule" class="w-2 h-2 rounded-full bg-[#3396F4] absolute left-1/2 -translate-x-1/2 bottom-2"></span>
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

        <div class="space-y-3">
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
