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
import { useRouter } from 'vue-router'
import { useAuth } from '../../stores/auth'
import api from '../../api'

import {
  User,
  Mail,
  Lock,
  Phone,
  Calendar,
  MapPin,
  Users
} from 'lucide-vue-next'

const router = useRouter()
const { signup } = useAuth()

const emit = defineEmits(['signup', 'navigateLogin'])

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

const errorMessage = ref('')
const loading = ref(false)

const handleSubmit = async () => {
  if (formData.value.password !== formData.value.confirmPassword) {
    customAlert('비밀번호가 일치하지 않습니다.')
    return
  }

  loading.value = true
  errorMessage.value = ''

  const signupData = {
    name: formData.value.name,
    nickname: formData.value.nickname,
    generation: 13,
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
    customAlert('회원가입이 완료되었습니다.', () => {
      router.push('/')
    })
  } else {
    errorMessage.value = typeof result.error === 'string' 
      ? result.error 
      : JSON.stringify(result.error)
    customAlert('회원가입 실패: ' + errorMessage.value)
  }
}

const formatClass = (e: any) => {
  let val = formData.value.class.replace(/[^0-9]/g, '');

  if (e.inputType?.includes('delete')) {
    val = val.slice(0, -1);
  }

  if (val) {
    formData.value.class = val + '반';
  } else {
    formData.value.class = '';
  }
};

const formatPhone = () => {
  let phone = formData.value.phone.replace(/\D/g, '');

  if (phone.length > 11) phone = phone.slice(0, 11);

  if (phone.length < 4) {
    formData.value.phone = phone;
  } else if (phone.length < 8) {
    formData.value.phone = `${phone.slice(0, 3)}-${phone.slice(3)}`;
  } else {
    formData.value.phone = `${phone.slice(0, 3)}-${phone.slice(3, 7)}-${phone.slice(7)}`;
  }
};

const emailId = ref('');
const emailDomain = ref('');
const customDomain = ref('');

const emailDomains = [
  'ssafy.com',
  'gmail.com',
  'naver.com',
  'daum.net',
  'hanmail.net',
  'kakao.com',
  'nate.com',
  'icloud.com',
  'custom'
];

const updateEmail = () => {
  const domain =
    emailDomain.value === 'custom'
      ? customDomain.value
      : emailDomain.value;

  formData.value.email =
    emailId.value && domain ? `${emailId.value}@${domain}` : '';
};

// 알림창 상태 관리
const showAlertModal = ref(false)
const alertModalMessage = ref('')
const confirmBtn = ref<HTMLButtonElement | null>(null)
const onAlertConfirm = ref<(() => void) | null>(null)

const closeAlert = () => {
  showAlertModal.value = false
  window.removeEventListener('keydown', handleKeyDown)
  if (onAlertConfirm.value) {
    onAlertConfirm.value()
    onAlertConfirm.value = null
  }
}

const handleKeyDown = (e: KeyboardEvent) => {
  if (e.key === 'Enter' || e.key === 'Escape') {
    closeAlert()
  }
}

const customAlert = (message: string, callback: (() => void) | null = null) => {
  alertModalMessage.value = message
  showAlertModal.value = true
  onAlertConfirm.value = callback
  // 엔터 키 이벤트 등록
  window.addEventListener('keydown', handleKeyDown)
  // 버튼에 포커스 (다음 틱에서)
  setTimeout(() => {
    confirmBtn.value?.focus()
  }, 0)
}

const checkEmail = async () => {
  if (!formData.value.email) {
    customAlert('이메일을 입력해주세요.')
    return
  }
  try {
    const response = await api.post('/auth/check-email/', { email: formData.value.email })
    if (response.data.available) {
      customAlert('사용 가능한 이메일입니다.')
    } else {
      customAlert('이미 사용 중인 이메일입니다.')
    }
  } catch (error) {
    console.error(error)
    customAlert('중복 확인 중 오류가 발생했습니다.')
  }
}

const checkNickname = async () => {
  if (!formData.value.nickname) {
    customAlert('닉네임을 입력해주세요.')
    return
  }
  try {
    const response = await api.post('/auth/check-nickname/', { nickname: formData.value.nickname })
    if (response.data.available) {
      customAlert('사용 가능한 닉네임입니다.')
    } else {
      customAlert('이미 사용 중인 닉네임입니다.')
    }
  } catch (error) {
    console.error(error)
    customAlert('중복 확인 중 오류가 발생했습니다.')
  }
}
const checkStudentId = async () => {
  if (!formData.value.studentId) {
    customAlert('학번을 입력해주세요.')
    return
  }
  try {
    const response = await api.post('/auth/check-student-number/', { student_number: formData.value.studentId })
    if (response.data.available) {
      customAlert('사용 가능한 학번입니다.')
    } else {
      customAlert('이미 등록된 학번입니다.')
    }
  } catch (error) {
    console.error(error)
    customAlert('중복 확인 중 오류가 발생했습니다.')
  }
}
</script>

<template>
  <div class="min-h-screen bg-[var(--bg-page)] flex items-center justify-center px-4 py-8">
    <div class="max-w-2xl w-full">

      <!-- 타이틀만 남기고 로고 이미지 제거 -->
      <div class="flex flex-col items-center justify-center mb-8">
        <h1 class="saas-title text-3xl font-bold">Alpha SSAFY</h1>
        <p class="saas-subtitle mt-1">회원가입</p>
      </div>

      <!-- Form Box -->
      <div class="saas-card">
        <form @submit.prevent="handleSubmit" class="space-y-5">
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <!-- 학번 -->
            <div>
              <label class="block text-sm text-[var(--text-body)] mb-2">학번</label>
              <div class="flex gap-2">
                <div class="relative flex-1">
                  <User class="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--text-muted)]" size="18"/>
                  <input v-model="formData.studentId" required placeholder="0123456"
                    class="saas-input pl-10" />
                </div>
                <button type="button" @click="checkStudentId" class="px-3 py-2 bg-gray-50 text-[var(--text-muted)] rounded-lg hover:bg-gray-100 text-sm whitespace-nowrap border border-[var(--border-light)] transition">
                  중복확인
                </button>
              </div>
            </div>

            <!-- 이름 -->
            <div>
              <label class="block text-sm text-[var(--text-body)] mb-2">이름</label>
              <div class="relative">
                <User class="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--text-muted)]" size="18"/>
                <input v-model="formData.name" required placeholder="김싸피"
                  class="saas-input pl-10" />
              </div>
            </div>

            <!-- Nickname(닉네임) -->
            <div>
              <label class="block text-sm text-gray-700 mb-2">닉네임</label>
              <div class="flex gap-2">
                <div class="relative flex-1">
                  <User class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size="18"/>
                  <input v-model="formData.nickname" required placeholder="닉네임 입력"
                    class="saas-input pl-10" />
                </div>
                <button type="button" @click="checkNickname" class="px-3 py-2 bg-gray-50 text-[var(--text-muted)] rounded-lg hover:bg-gray-100 text-sm whitespace-nowrap border border-[var(--border-light)] transition">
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
                  class="saas-input pl-10">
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
                <input v-model="formData.class" @input="formatClass" placeholder="2반"
                  class="saas-input pl-10" />
              </div>
            </div>

            <!-- 생년월일 -->
            <div>
              <label class="block text-sm text-gray-700 mb-2">생년월일</label>
              <div class="relative">
                <Calendar class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size="18"/>
                <input type="date" v-model="formData.birth"
                  class="saas-input pl-10" />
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
                  class="saas-input pl-10"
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
                class="w-1/2 saas-input pl-10"
              />
              <Mail class="absolute left-3 text-gray-400" size="18"/>

              <!-- @ -->
              <span class="text-gray-500 font-medium">@</span>

              <!-- 이메일 도메인 선택 -->
              <select
                v-model="emailDomain"
                @change="updateEmail"
                class="w-1/2 saas-input px-3"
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
              class="saas-input"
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
                  class="saas-input pl-10" />
              </div>
            </div>

            <div>
              <label class="block text-sm text-gray-700 mb-2">비밀번호 확인</label>
              <div class="relative">
                <Lock class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size="18"/>
                <input type="password" v-model="formData.confirmPassword"
                  class="saas-input pl-10" />
              </div>
            </div>
          </div>

          <!-- 버튼 -->
          <button type="submit"
            class="w-full btn-primary py-3 rounded-lg transition mt-6">
            회원가입
          </button>
        </form>

        <div class="mt-6 text-center text-gray-600 text-sm">
          이미 계정이 있으신가요?
          <button @click="router.push('/login')" class="text-[var(--primary-blue)] font-medium hover:underline ml-1">
            로그인
          </button>
        </div>
      </div>
    </div>

    <!-- 첫 번째 사진 디자인 그대로! 화면 정중앙 배치 커스텀 모달 -->
    <Teleport to="body">
      <div v-if="showAlertModal" class="fixed inset-0 flex items-center justify-center z-[99999]" style="background-color: rgba(0, 0, 0, 0.4);">
        <div style="background-color: #25211e; color: white; padding: 32px; border-radius: 28px; width: 420px; max-width: 90vw; box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.5);">
          <div style="margin-bottom: 24px;">
            <h3 style="margin: 0 0 20px 0; font-size: 18px; font-weight: 700;">localhost:5173 내용:</h3>
            <p style="margin: 0; font-size: 17px; font-weight: 500; line-height: 1.5;">{{ alertModalMessage }}</p>
          </div>
          <div style="display: flex; justify-content: flex-end; margin-top: 40px;">
            <button 
              ref="confirmBtn"
              @click="closeAlert"
              style="background-color: #ffbd8e; color: #25211e; border: none; padding: 12px 32px; border-radius: 24px; font-size: 16px; font-weight: 800; cursor: pointer; transition: opacity 0.2s;"
              onmouseover="this.style.opacity='0.9'"
              onmouseout="this.style.opacity='1'"
            >
              확인
            </button>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>