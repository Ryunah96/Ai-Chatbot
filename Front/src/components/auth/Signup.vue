<!-- // ---------------------------------------------------------
//
// 📌 Signup.vue — SSAFY 학생 회원가입 컴포넌트
//
// 기능 요약:
// - 학생 정보를 입력받아 회원가입(API) 진행
// - 이름/학번/지역/반/생년월일/핸드폰/이메일/비밀번호 입력 처리
// - 이메일 도메인 자동 조합 기능 제공 (직접입력 가능)
// - 비밀번호 일치 여부 검증
// - 회원가입 성공 시 메인('/') 또는 로그인 페이지로 이동
// - 휴대폰 번호 자동 하이픈 포맷팅
//
// --------------------------------------------------------- -->

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router' // 라우팅: 회원가입 성공 후 홈으로 이동
import { useAuth } from '../../stores/auth' // Pinia Auth Store: signup API 사용
import api from '../../api'

// lucide 아이콘 (UI 입력창 좌측의 아이콘들)
import {
  User,
  Mail,
  Lock,
  Phone,
  Calendar,
  MapPin,
  Users
} from 'lucide-vue-next'
import logo from '@/assets/logo.png' // 상단 로고 이미지

const router = useRouter()
const { signup } = useAuth() // Pinia signup 호출 함수

// 회원가입 이벤트를 부모에서 받을 수 있도록
const emit = defineEmits(['signup', 'navigateLogin'])

// 회원가입 입력 데이터(Form) -> 양방향 바인딩으로 UI와 연동됨
const formData = ref({
  studentId: '',
  region: '대전',
  class: '',
  name: '',
  nickname: '',
  birth: '',
  phone: '',
  email: '',
  password: '',
  confirmPassword: '',
})

const errorMessage = ref('') // 회원가입 실패 시 표시되는 에러 메시지
const loading = ref(false) // API 요청 로딩 상태


// ---------------------------------------------------------
// 📌 handleSubmit() — 회원가입 버튼 클릭 시 실행되는 핵심 함수
//
// - 비밀번호 일치 여부 검사
// - API에 보낼 데이터(signupData) 형식 변환
// - signup(signupData) 호출
// - 성공/실패에 따른 UI 처리
// ---------------------------------------------------------
const handleSubmit = async () => {
  if (formData.value.password !== formData.value.confirmPassword) {
    alert('비밀번호가 일치하지 않습니다.')
    return
  }

  loading.value = true
  errorMessage.value = ''

  // 백엔드 API 스펙에 맞추어 필드명을 변환한 signup 데이터
  const signupData = {
    name: formData.value.name,
    nickname: formData.value.nickname,
    generation: 13,  // 기본 기수(필요 시 동적 변경 가능)
    region: formData.value.region,
    class_no: formData.value.class,
    email: formData.value.email,
    phone: formData.value.phone,
    join_date: formData.value.birth || '2025-01-01',
    expected_graduation: '2025-12-31',
    status: '재학',
    student_number: formData.value.studentId,
    password: formData.value.password,
    confirm_password: formData.value.confirmPassword
  }

  const result = await signup(signupData)
  loading.value = false

  if (result.success) {
    alert('회원가입 성공!')
    router.push('/') // // 회원가입 성공 → 홈(로그인 후 챗봇 화면)
  } else {
    errorMessage.value = typeof result.error === 'string' 
      ? result.error 
      : JSON.stringify(result.error)
    alert('회원가입 실패: ' + errorMessage.value)
  }
}

// 핸드폰 번호
// ---------------------------------------------------------
// 📌 전화번호 입력 자동 포맷터 (010-1234-5678 형태)
//
// - 숫자만 추출
// - 3-4-4 포맷으로 자동 하이픈 삽입
// ---------------------------------------------------------
const formatPhone = () => {
  let phone = formData.value.phone.replace(/\D/g, ''); // 숫자만 남기기

  // 최대 길이 제한
  if (phone.length > 11) phone = phone.slice(0, 11);

  if (phone.length < 4) {
    formData.value.phone = phone;
  } else if (phone.length < 8) {
    formData.value.phone = `${phone.slice(0, 3)}-${phone.slice(3)}`;
  } else {
    formData.value.phone = `${phone.slice(0, 3)}-${phone.slice(3, 7)}-${phone.slice(7)}`;
  }
};

// 이메일

// ---------------------------------------------------------
// 📌 이메일 입력 분리 처리 (아이디 / 도메인 선택)
//
// - 이메일 아이디 입력부(emailId)
// - 도메인 선택 select(emailDomain)
// - custom 선택 시 직접입력(customDomain)
// - 최종 email 은 emailId + '@' + domain 조합
// ---------------------------------------------------------
const emailId = ref('');
const emailDomain = ref('');
const customDomain = ref('');

// 선택 가능한 이메일 도메인 목록
const emailDomains = [
  'ssafy.com',
  'gmail.com',
  'naver.com',
  'naver.co.kr',
  'daum.net',
  'hanmail.net',
  'kakao.com',
  'nate.com',
  'outlook.com',
  'hotmail.com',
  'yahoo.com',
  'icloud.com',
  'custom'  // 직접 입력 옵션
];

// emailId 또는 domain 변경 시 email 업데이트
const updateEmail = () => {
  const domain =
    emailDomain.value === 'custom'
      ? customDomain.value
      : emailDomain.value;

  formData.value.email =
    emailId.value && domain ? `${emailId.value}@${domain}` : '';
};

// 중복 확인 함수
const checkEmail = async () => {
  if (!formData.value.email) {
    alert('이메일을 입력해주세요.')
    return
  }
  try {
    const response = await api.post('/auth/check-email/', { email: formData.value.email })
    if (response.data.available) {
      alert('사용 가능한 이메일입니다.')
    } else {
      alert('이미 사용 중인 이메일입니다.')
    }
  } catch (error) {
    console.error(error)
    alert('중복 확인 중 오류가 발생했습니다.')
  }
}

const checkNickname = async () => {
  if (!formData.value.nickname) {
    alert('닉네임을 입력해주세요.')
    return
  }
  try {
    const response = await api.post('/auth/check-nickname/', { nickname: formData.value.nickname })
    if (response.data.available) {
      alert('사용 가능한 닉네임입니다.')
    } else {
      alert('이미 사용 중인 닉네임입니다.')
    }
  } catch (error) {
    console.error(error)
    alert('중복 확인 중 오류가 발생했습니다.')
  }
}



</script>

<template>
  <div class="min-h-screen bg-gradient-to-br from-[#3396F4] to-[#1976D2] flex items-center justify-center px-4 py-8">
    <div class="max-w-2xl w-full">

      <!-- Logo -->
      <div class="flex flex-col items-center justify-center mb-8">
        <div class="flex items-center justify-center w-18 h-18 rounded-full shadow-xl mb-8 bg-white/10 backdrop-blur">
          <img
            :src="logo"
            alt="logo"
            class="w-20 h-20 object-contain"
          />
        </div>
        <h1 class="text-white text-3xl font-bold">SSAFY AI 비서</h1>
        <p class="text-blue-100 mt-1">회원가입</p>
      </div>

      

      <!-- Form Box -->
      <div class="bg-white rounded-2xl shadow-2xl p-8">
        <form @submit.prevent="handleSubmit" class="space-y-5">
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <!-- 학번 -->
            <div>
              <label class="block text-sm text-gray-700 mb-2">학번</label>
              <div class="relative">
                <User class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size="18"/>
                <input v-model="formData.studentId" required placeholder="0123456"
                  class="w-full pl-10 pr-4 py-2.5 border rounded-lg focus:ring-2 focus:ring-[#3396F4]" />
              </div>
            </div>

            <!-- 이름 -->
            <div>
              <label class="block text-sm text-gray-700 mb-2">이름</label>
              <div class="relative">
                <User class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size="18"/>
                <input v-model="formData.name" required placeholder="김싸피"
                  class="w-full pl-10 pr-4 py-2.5 border rounded-lg focus:ring-2 focus:ring-[#3396F4]" />
              </div>
            </div>

            <!-- Nickname(닉네임) -->
            <div>
              <label class="block text-sm text-gray-700 mb-2">Nickname</label>
              <div class="flex gap-2">
                <div class="relative flex-1">
                  <User class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size="18"/>
                  <input v-model="formData.nickname" required placeholder="닉네임 입력"
                    class="w-full pl-10 pr-4 py-2.5 border rounded-lg focus:ring-2 focus:ring-[#3396F4]" />
                </div>
                <button type="button" @click="checkNickname" class="px-3 py-2 bg-gray-100 text-gray-600 rounded-lg hover:bg-gray-200 text-sm whitespace-nowrap">
                  중복확인
                </button>
              </div>
            </div>

            <!-- 지역 -->
            <div>
              <label class="block text-sm text-gray-700 mb-2">지역</label>
              <div class="relative">
                <MapPin class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size="18"/>
                <select v-model="formData.region"
                  class="w-full pl-10 pr-4 py-2.5 border rounded-lg focus:ring-2 focus:ring-[#3396F4]">
                  <option>서울</option>
                  <option>대전</option>
                  <option>광주</option>
                  <option>구미</option>
                  <option>부울경</option>
                </select>
              </div>
            </div>

            <!-- 반 -->
            <div>
              <label class="block text-sm text-gray-700 mb-2">반</label>
              <div class="relative">
                <Users class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size="18"/>
                <input v-model="formData.class" placeholder="5반"
                  class="w-full pl-10 pr-4 py-2.5 border rounded-lg focus:ring-2 focus:ring-[#3396F4]" />
              </div>
            </div>

            <!-- 생년월일 -->
            <div>
              <label class="block text-sm text-gray-700 mb-2">생년월일</label>
              <div class="relative">
                <Calendar class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size="18"/>
                <input type="date" v-model="formData.birth"
                  class="w-full pl-10 pr-4 py-2.5 border rounded-lg focus:ring-2 focus:ring-[#3396F4]" />
              </div>
            </div>

            <!-- 휴대폰 -->
            <div>
              <label class="block text-sm text-gray-700 mb-2">핸드폰 번호</label>
              <div class="relative">
                <Phone class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size="18"/>
                <input
                  v-model="formData.phone"
                  @input="formatPhone"
                  placeholder="010-1234-5678"
                  class="w-full pl-10 pr-4 py-2.5 border rounded-lg focus:ring-2 focus:ring-[#3396F4]"
                />
              </div>
            </div>
          </div>

          <!-- 이메일 -->
          <div>
          <label class="block text-sm text-gray-700 mb-2">이메일</label>
          <div class="flex gap-2">
            <div class="relative flex gap-2 items-center flex-1">

              <!-- 이메일 아이디 입력 -->
              <input
                v-model="emailId"
                @input="updateEmail"
                placeholder="example"
                class="w-1/2 pl-10 pr-4 py-2.5 border rounded-lg focus:ring-2 focus:ring-[#3396F4]"
              />
              <Mail class="absolute left-3 text-gray-400" size="18"/>

              <!-- @ -->
              <span class="text-gray-500 font-medium">@</span>

              <!-- 이메일 도메인 선택 -->
              <select
                v-model="emailDomain"
                @change="updateEmail"
                class="w-1/2 py-2.5 border rounded-lg focus:ring-2 focus:ring-[#3396F4]"
              >
                <option disabled value="">도메인 선택</option>
                <option
                  v-for="(domain, index) in emailDomains"
                  :key="index"
                  :value="domain"
                >
                  {{ domain === 'custom' ? '직접 입력' : domain }}
                </option>
              </select>
            </div>
            <button type="button" @click="checkEmail" class="px-3 py-2 bg-gray-100 text-gray-600 rounded-lg hover:bg-gray-200 text-sm whitespace-nowrap">
              중복확인
            </button>
          </div>

          <!-- 직접입력: 사용자 도메인 입력 -->
          <div v-if="emailDomain === 'custom'" class="mt-2">
            <input
              v-model="customDomain"
              @input="updateEmail"
              placeholder="custom.com"
              class="w-full pl-4 pr-4 py-2.5 border rounded-lg focus:ring-2 focus:ring-[#3396F4]"
            />
          </div>
        </div>


          <!-- 비밀번호 -->
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label class="block text-sm text-gray-700 mb-2">비밀번호</label>
              <div class="relative">
                <Lock class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size="18"/>
                <input type="password" v-model="formData.password"
                  class="w-full pl-10 py-2.5 border rounded-lg focus:ring-2 focus:ring-[#3396F4]" />
              </div>
            </div>

            <div>
              <label class="block text-sm text-gray-700 mb-2">비밀번호 확인</label>
              <div class="relative">
                <Lock class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size="18"/>
                <input type="password" v-model="formData.confirmPassword"
                  class="w-full pl-10 py-2.5 border rounded-lg focus:ring-2 focus:ring-[#3396F4]" />
              </div>
            </div>
          </div>

          <!-- 버튼 -->
          <button type="submit"
            class="w-full bg-[#3396F4] text-white py-3 rounded-lg hover:bg-[#1976D2] transition mt-6">
            회원가입
          </button>
        </form>

        <div class="mt-6 text-center text-gray-600 text-sm">
          이미 계정이 있으신가요?
          <button @click="router.push('/login')" class="text-[#3396F4] font-medium hover:underline ml-1">
            로그인
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
