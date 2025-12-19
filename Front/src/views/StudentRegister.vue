<template>
  <div class="min-h-screen bg-[var(--bg-page)] py-12 px-4 sm:px-6 lg:px-8 flex items-center justify-center">
    <div class="saas-card max-w-2xl w-full shadow-2xl animate-in fade-in slide-in-from-bottom-4 duration-700">
      <div class="text-center mb-10">
        <h2 class="saas-title text-3xl mb-2">학생 등록</h2>
        <p class="saas-subtitle">SSAFY AI 시스템에 새로운 학생 정보를 등록합니다.</p>
      </div>

      <form @submit.prevent="registerStudent" class="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div class="form-group flex flex-col gap-1.5">
          <label for="name" class="text-sm font-bold text-[var(--text-body)]">이름</label>
          <input type="text" id="name" v-model="student.name" required class="saas-input" placeholder="성함을 입력하세요">
        </div>

        <div class="form-group flex flex-col gap-1.5">
          <label for="generation" class="text-sm font-bold text-[var(--text-body)]">기수</label>
          <input type="number" id="generation" v-model="student.generation" required class="saas-input" placeholder="기수를 입력하세요 (예: 12)">
        </div>

        <div class="form-group flex flex-col gap-1.5">
          <label for="region" class="text-sm font-bold text-[var(--text-body)]">지역</label>
          <input type="text" id="region" v-model="student.region" required class="saas-input" placeholder="지역을 입력하세요 (예: 서울)">
        </div>

        <div class="form-group flex flex-col gap-1.5">
          <label for="class_no" class="text-sm font-bold text-[var(--text-body)]">반</label>
          <input type="text" id="class_no" v-model="student.class_no" required class="saas-input" placeholder="반 번호를 입력하세요">
        </div>

        <div class="form-group flex flex-col gap-1.5 md:col-span-2">
          <label for="email" class="text-sm font-bold text-[var(--text-body)]">이메일</label>
          <input type="email" id="email" v-model="student.email" required class="saas-input" placeholder="email@example.com">
        </div>

        <div class="form-group flex flex-col gap-1.5">
          <label for="phone" class="text-sm font-bold text-[var(--text-body)]">전화번호</label>
          <input type="text" id="phone" v-model="student.phone" required class="saas-input" placeholder="010-0000-0000">
        </div>

        <div class="form-group flex flex-col gap-1.5">
          <label for="status" class="text-sm font-bold text-[var(--text-body)]">상태</label>
          <input type="text" id="status" v-model="student.status" required class="saas-input" placeholder="재학중 / 휴학 등">
        </div>

        <div class="form-group flex flex-col gap-1.5">
          <label for="join_date" class="text-sm font-bold text-[var(--text-body)]">입소일</label>
          <input type="date" id="join_date" v-model="student.join_date" required class="saas-input">
        </div>

        <div class="form-group flex flex-col gap-1.5">
          <label for="expected_graduation" class="text-sm font-bold text-[var(--text-body)]">수료 예정일</label>
          <input type="date" id="expected_graduation" v-model="student.expected_graduation" required class="saas-input">
        </div>

        <div class="form-group flex flex-col gap-1.5">
          <label for="student_number" class="text-sm font-bold text-[var(--text-body)]">학번</label>
          <input type="text" id="student_number" v-model="student.student_number" class="saas-input" placeholder="학번을 입력하세요">
        </div>

        <div class="form-group flex flex-col gap-1.5">
          <label for="nickname" class="text-sm font-bold text-[var(--text-body)]">닉네임</label>
          <input type="text" id="nickname" v-model="student.nickname" class="saas-input" placeholder="닉네임을 입력하세요">
        </div>

        <div class="md:col-span-2 mt-4">
          <button type="submit" class="btn-primary w-full py-3 rounded-xl font-bold shadow-lg shadow-blue-500/20 hover:shadow-blue-500/40 transition-all">
            학생 등록하기
          </button>
        </div>
      </form>

      <div v-if="message" 
           class="mt-6 p-4 rounded-lg text-center font-medium animate-in fade-in"
           :class="message.includes('Error') ? 'bg-red-50 text-red-600' : 'bg-blue-50 text-[var(--primary-blue)]'">
        {{ message }}
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import api from '../api';

const student = ref({
  name: '',
  generation: '',
  region: '',
  class_no: '',
  email: '',
  phone: '',
  join_date: '',
  expected_graduation: '',
  status: '',
  student_number: '',
  nickname: ''
});

const message = ref('');

const registerStudent = async () => {
  try {
    const response = await api.post('/students/', student.value);
    message.value = '학생이 성공적으로 등록되었습니다!';
    console.log(response.data);
    // Reset form
    student.value = {
      name: '',
      generation: '',
      region: '',
      class_no: '',
      email: '',
      phone: '',
      join_date: '',
      expected_graduation: '',
      status: '',
      student_number: '',
      nickname: ''
    };
  } catch (error) {
    console.error(error);
    message.value = 'Error: 학생 등록 중 오류가 발생했습니다.';
  }
};
</script>

<style scoped>
@keyframes fade-in {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes slide-in-from-bottom {
  from { transform: translateY(20px); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}

.animate-in {
  animation-fill-mode: both;
}

.fade-in {
  animation-name: fade-in;
}

.slide-in-from-bottom-4 {
  animation-name: slide-in-from-bottom;
}
</style>
