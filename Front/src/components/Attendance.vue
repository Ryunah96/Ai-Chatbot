<script setup lang="ts">
import { TrendingUp, CheckCircle, Clock, XCircle, AlertTriangle, Info } from "lucide-vue-next"

const props = defineProps<{
  userData: {
    attendanceRate: number
  }
}>()

const summary = {
  attendance: 42,
  late: 7,
  absent: 1
}

const records = [
  { date: "2025-11-28", status: "출석", checkIn: "09:00", checkOut: "18:00" },
  { date: "2025-11-27", status: "출석", checkIn: "08:55", checkOut: "18:05" },
  { date: "2025-11-26", status: "지각", checkIn: "09:15", checkOut: "18:00" },
  { date: "2025-11-25", status: "출석", checkIn: "09:00", checkOut: "18:10" },
  { date: "2025-11-22", status: "지각", checkIn: "09:20", checkOut: "18:00" },
  { date: "2025-11-21", status: "출석", checkIn: "08:50", checkOut: "18:00" },
  { date: "2025-11-20", status: "결석", checkIn: "-", checkOut: "-" },
  { date: "2025-11-19", status: "출석", checkIn: "09:00", checkOut: "18:00" },
  { date: "2025-11-18", status: "지각", checkIn: "09:25", checkOut: "18:00" },
  { date: "2025-11-15", status: "출석", checkIn: "08:55", checkOut: "18:00" }
]

const statusIcon = (s: string) =>
  s === "출석" ? CheckCircle :
  s === "지각" ? Clock :
  XCircle

const statusColor = (s: string) =>
  s === "출석" ? "bg-green-100 text-green-600" :
  s === "지각" ? "bg-yellow-100 text-yellow-600" :
  "bg-red-100 text-red-600"
</script>


<template>
  <div class="max-w-6xl mx-auto pb-10">

    <!-- 제목 -->
    <h2 class="text-2xl text-gray-800 mb-6">출결 관리</h2>

  <!-- 상단 요약 카드 -->
  <div class="max-w-6xl mx-auto grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">

    <!-- 출석률 -->
    <div class="bg-white rounded-xl shadow-md px-4 py-4 flex flex-col justify-center">
      <div class="flex items-center justify-between mb-2">
        <p class="text-gray-500 text-sm">출석률</p>
        <TrendingUp size="22" class="text-[#3396F4]" />
      </div>
      <p class="text-3xl font-semibold mt-2">{{ props.userData.attendanceRate }}%</p>
    </div>

    <!-- 출석 -->
    <div class="bg-white rounded-xl shadow-md px-4 py-4 flex flex-col justify-center">
      <div class="flex justify-between">
        <p class="text-gray-500 text-sm">출석</p>
        <CheckCircle size="22" class="text-green-500" />
      </div>
      <p class="text-3xl font-semibold mt-2">{{ summary.attendance }}회</p>
    </div>

    <!-- 지각 -->
    <div class="bg-white rounded-xl shadow-md px-4 py-4 flex flex-col justify-center">
      <div class="flex justify-between">
        <p class="text-gray-500 text-sm">지각</p>
        <Clock size="22" class="text-yellow-500" />
      </div>
      <p class="text-3xl font-semibold mt-2">{{ summary.late }}회</p>
    </div>

    <!-- 결석 -->
    <div class="bg-white rounded-xl shadow-md px-4 py-4 flex flex-col justify-center">
      <div class="flex justify-between">
        <p class="text-gray-500 text-sm">결석</p>
        <XCircle size="22" class="text-red-500" />
      </div>
      <p class="text-3xl font-semibold mt-2">{{ summary.absent }}회</p>
    </div>

  </div>

    <!-- Alert -->
    <div class="bg-yellow-50 border border-yellow-200 rounded-md p-4 text-yellow-700 text-sm flex items-start gap-2 mb-6">
      <AlertTriangle size="18" class="mt-0.5" />
      지각 {{ summary.late }}회 기록으로 근태 주의 대상입니다.
      지각 3회 추가 시 경고 조치가 취해집니다.
    </div>

    <!-- 규정 -->
    <div class="bg-blue-50 border border-blue-200 rounded-xl p-5 mb-6">
      <div class="flex items-center gap-2 mb-3 text-blue-600 font-semibold">
        <Info size="18" />
        SSAFY 출결 규정
      </div>
      <ul class="text-sm text-blue-700 space-y-1">
        <li>• 지각 3회 = 결석 1회</li>
        <li>• 총 결석 5회 이상 시 수료 불가</li>
        <li>• 09:00까지 입실 완료 필수</li>
      </ul>
    </div>

    <!-- 테이블 -->
    <div class="bg-white rounded-xl shadow-lg overflow-hidden">
      <table class="w-full text-sm">
        <thead class="bg-gray-50 border-b">
          <tr>
            <th class="px-6 py-3 text-left text-gray-600">날짜</th>
            <th class="px-6 py-3 text-left text-gray-600">상태</th>
            <th class="px-6 py-3 text-left text-gray-600">입실 시간</th>
            <th class="px-6 py-3 text-left text-gray-600">퇴실 시간</th>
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
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Footer -->
    <p class="text-xs text-gray-400 text-center mt-6">
      © 2025 SSAFY AI 비서, Samsung SW Academy For Youth.
    </p>

  </div>
</template>
