<script setup lang="ts">
import { ref, computed } from "vue"
import { Plus, Calendar as CalendarIcon, Bell, X, Edit, Trash2 } from "lucide-vue-next"

interface ScheduleItem {
  id: number
  title: string
  category: string
  startDate: string
  endDate: string
  reminder: boolean
}

const props = defineProps<{
  userData: any
}>()

// 일정 목록
const schedules = ref<ScheduleItem[]>([
  { id: 1, title: "알고리즘 라이브", category: "수업", startDate: "2025-12-01", endDate: "2025-12-01", reminder: true },
  { id: 2, title: "프로젝트 중간 발표", category: "발표", startDate: "2025-12-02", endDate: "2025-12-02", reminder: true }
])

const showAddModal = ref(false)
const newSchedule = ref<Partial<ScheduleItem>>({
  title: "",
  category: "수업",
  startDate: "",
  endDate: "",
  reminder: false,
})

// 카테고리 색 지정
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

// 일정 추가
const handleAddSchedule = () => {
  if (!newSchedule.value.title || !newSchedule.value.startDate || !newSchedule.value.endDate) {
    alert("모든 필드를 입력해주세요.")
    return
  }

  schedules.value.push({
    id: schedules.value.length + 1,
    title: newSchedule.value.title!,
    category: newSchedule.value.category!,
    startDate: newSchedule.value.startDate!,
    endDate: newSchedule.value.endDate!,
    reminder: !!newSchedule.value.reminder
  })

  showAddModal.value = false
  newSchedule.value = { title: "", category: "수업", startDate: "", endDate: "", reminder: false }
}

// 일정 삭제
const handleDeleteSchedule = (id: number) => {
  schedules.value = schedules.value.filter((s) => s.id !== id)
}

// 달력 날짜 정보 생성
const calendarDays = computed(() => {
  return Array.from({ length: 35 }, (_, i) => {
    const day = i - 5 + 1
    return {
      number: day,
      valid: day > 0 && day <= 31,
      hasSchedule: schedules.value.some(s => new Date(s.startDate).getDate() === day)
    }
  })
})
</script>

<template>
  <div class="max-w-6xl mx-auto">
    <div class="flex items-center justify-between mb-6">
      <h2 class="text-2xl text-gray-800">일정 관리</h2>
      <button class="flex items-center gap-2 px-4 py-2 bg-[#3396F4] text-white rounded-lg hover:bg-[#1976D2]"
        @click="showAddModal = true">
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

      <div class="divide-y">
        <div v-for="item in schedules" :key="item.id" class="p-4 hover:bg-gray-50">
          <div class="flex items-start justify-between">
            <div>
              <div class="flex items-center gap-2 mb-1">
                <p class="font-semibold text-gray-700">{{ item.title }}</p>
                <Bell v-if="item.reminder" size="16" class="text-yellow-500" />
              </div>
              <div class="flex gap-2 text-sm">
                <span :class="'px-2 py-1 rounded-full text-xs ' + getCategoryColor(item.category)">
                  {{ item.category }}
                </span>
                <span class="flex items-center gap-1 text-gray-600">
                  <CalendarIcon size="14" />
                  {{ item.startDate }} <span v-if="item.endDate !== item.startDate">~ {{ item.endDate }}</span>
                </span>
              </div>
            </div>

            <div class="flex gap-2">
              <button class="p-2 hover:bg-gray-200 rounded-lg">
                <Edit size="16" class="text-gray-500" />
              </button>
              <button class="p-2 hover:bg-red-100 rounded-lg" @click="handleDeleteSchedule(item.id)">
                <Trash2 size="16" class="text-red-500" />
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 일정 추가 모달 -->
    <div v-if="showAddModal" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4">
      <div class="bg-white rounded-xl shadow-lg p-6 max-w-md w-full">
        <div class="flex justify-between mb-4">
          <h3 class="text-lg font-semibold">일정 추가</h3>
          <button class="p-1 hover:bg-gray-100 rounded" @click="showAddModal = false">
            <X size="20" />
          </button>
        </div>

        <div class="space-y-3">
          <input v-model="newSchedule.title" placeholder="일정 제목"
            class="w-full p-2 border rounded-lg focus:ring-[#3396F4] focus:ring-2" />

          <select v-model="newSchedule.category" class="w-full p-2 border rounded-lg">
            <option value="수업">수업</option>
            <option value="발표">발표</option>
            <option value="상담">상담</option>
            <option value="회의">회의</option>
            <option value="평가">평가</option>
            <option value="과제">과제</option>
          </select>

          <input type="date" v-model="newSchedule.startDate" class="w-full p-2 border rounded-lg" />
          <input type="date" v-model="newSchedule.endDate" class="w-full p-2 border rounded-lg" />

          <label class="flex items-center gap-2 text-sm text-gray-600">
            <input type="checkbox" v-model="newSchedule.reminder" class="w-4 h-4" />
            리마인더 설정
          </label>

          <button @click="handleAddSchedule"
            class="w-full bg-[#3396F4] text-white py-3 rounded-lg hover:bg-[#1976D2]">
            일정 추가
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
