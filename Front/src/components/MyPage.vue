<script setup lang="ts">
import { ref } from "vue"
import { Edit2, Save, X, Award } from "lucide-vue-next"

const props = defineProps<{
  userData: {
    studentId: string
    name: string
    region: string
    class: string
    birth: string
    phone: string
    email: string
    title: string
    titleRank: number
  }
  setUserData: (data: any) => void
}>()

const isEditing = ref(false)
const formData = ref({ ...props.userData })

const handleSave = () => {
  props.setUserData(formData.value)
  isEditing.value = false
}

const handleCancel = () => {
  formData.value = { ...props.userData }
  isEditing.value = false
}
</script>

<template>
  <div class="max-w-5xl mx-auto pb-16 px-4">
    <!-- 상단 제목 + 수정 버튼 -->
    <div class="flex items-center justify-between mb-6">
      <h2 class="text-2xl text-gray-800 font-bold">마이페이지</h2>

      <button
        v-if="!isEditing"
        @click="isEditing = true"
        class="flex items-center gap-2 px-4 py-2 bg-[#3396F4] text-white rounded-lg hover:bg-[#1976D2] transition"
      >
        <Edit2 size="18" />
        정보 수정
      </button>
    </div>

    <!-- 칭호 카드 -->
    <div class="bg-gradient-to-r from-purple-500 to-pink-500 text-white rounded-xl shadow-lg p-6 mb-8">
      <div class="flex items-center gap-3 mb-2">
        <Award size="28" />
        <h3 class="text-xl font-semibold">내 칭호</h3>
      </div>
      <p class="text-3xl font-bold">{{ props.userData.title }}</p>
      <p class="text-purple-100 mt-1">
        상위 {{ props.userData.titleRank }}% 지각 기록으로 획득! 🎉
      </p>
    </div>

    <!-- 개인 정보 카드 -->
    <div class="bg-white rounded-xl shadow-lg p-8">
      <h3 class="text-lg text-gray-800 font-semibold mb-6">개인 정보</h3>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-6">

        <!-- 학번 -->
        <div>
          <label class="text-sm font-medium text-gray-600">학번</label>
          <input
            v-if="isEditing"
            v-model="formData.studentId"
            type="text"
            class="w-full mt-2 px-4 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]"
          />
          <p v-else class="mt-2 text-gray-800 bg-gray-50 px-4 py-2 rounded-lg">{{ props.userData.studentId }}</p>
        </div>

        <!-- 이름 -->
        <div>
          <label class="text-sm font-medium text-gray-600">이름</label>
          <input
            v-if="isEditing"
            v-model="formData.name"
            type="text"
            class="w-full mt-2 px-4 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]"
          />
          <p v-else class="mt-2 text-gray-800 bg-gray-50 px-4 py-2 rounded-lg">{{ props.userData.name }}</p>
        </div>

        <!-- 지역 -->
        <div>
          <label class="text-sm font-medium text-gray-600">지역</label>
          <select
            v-if="isEditing"
            v-model="formData.region"
            class="w-full mt-2 px-4 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]"
          >
            <option>서울</option>
            <option>대전</option>
            <option>광주</option>
            <option>구미</option>
            <option>부울경</option>
          </select>
          <p v-else class="mt-2 text-gray-800 bg-gray-50 px-4 py-2 rounded-lg">{{ props.userData.region }}</p>
        </div>

        <!-- 반 -->
        <div>
          <label class="text-sm font-medium text-gray-600">반</label>
          <input
            v-if="isEditing"
            v-model="formData.class"
            type="text"
            class="w-full mt-2 px-4 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]"
          />
          <p v-else class="mt-2 text-gray-800 bg-gray-50 px-4 py-2 rounded-lg">{{ props.userData.class }}</p>
        </div>

        <!-- 생년월일 -->
        <div>
          <label class="text-sm font-medium text-gray-600">생년월일</label>
          <input
            v-if="isEditing"
            v-model="formData.birth"
            type="date"
            class="w-full mt-2 px-4 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]"
          />
          <p v-else class="mt-2 text-gray-800 bg-gray-50 px-4 py-2 rounded-lg">{{ props.userData.birth }}</p>
        </div>

        <!-- 핸드폰 번호 -->
        <div>
          <label class="text-sm font-medium text-gray-600">핸드폰 번호</label>
          <input
            v-if="isEditing"
            v-model="formData.phone"
            type="tel"
            class="w-full mt-2 px-4 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]"
          />
          <p v-else class="mt-2 text-gray-800 bg-gray-50 px-4 py-2 rounded-lg">{{ props.userData.phone }}</p>
        </div>

        <!-- 이메일 -->
        <div class="md:col-span-2">
          <label class="text-sm font-medium text-gray-600">이메일</label>
          <input
            v-if="isEditing"
            v-model="formData.email"
            type="email"
            class="w-full mt-2 px-4 py-2 border rounded-lg focus:ring-2 focus:ring-[#3396F4]"
          />
          <p v-else class="mt-2 text-gray-800 bg-gray-50 px-4 py-2 rounded-lg">{{ props.userData.email }}</p>
        </div>
      </div>

      <!-- 버튼 영역 -->
      <div v-if="isEditing" class="flex gap-3 mt-6">
        <button
          @click="handleSave"
          class="flex items-center gap-2 px-4 py-2 bg-[#3396F4] text-white rounded-lg hover:bg-[#1976D2] transition"
        >
          <Save size="18" /> 저장
        </button>

        <button
          @click="handleCancel"
          class="flex items-center gap-2 px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition"
        >
          <X size="18" /> 취소
        </button>
      </div>

    </div>
  </div>
</template>
