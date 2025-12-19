import { createRouter, createWebHistory } from 'vue-router'
import { useAuth } from '@/stores/auth'

import HomeView from '../views/HomeView.vue'
import Login from '../components/auth/Login.vue'
import Signup from '../components/auth/Signup.vue'
import StudentRegister from '../views/StudentRegister.vue'

import ChatBot from '../components/chatbot/ChatBot.vue'
import Algorithm from '../components/academics/Algorithm.vue'
import Community from '../components/community/Community.vue'
import Attendance from '../components/academics/Attendance.vue'
import Evaluation from '../components/academics/Evaluation.vue'
import Schedule from '../components/academics/Schedule.vue'
import MyPage from '../components/common/MyPage.vue'
import CodeView from '../views/CodeView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    // 🔐 인증 관련 (레이아웃 없음)
    {
      path: '/login',
      name: 'login',
      component: Login,
    },
    {
      path: '/signup',
      name: 'signup',
      component: Signup,
    },
    {
      path: '/register',
      name: 'register',
      component: StudentRegister,
    },

    // 🏠 메인 영역 (HomeView + Layout)
    {
      path: '/',
      component: HomeView,
      children: [
        // 기본 진입 → 챗봇
        {
          path: '',
          redirect: 'chatbot',
        },
        {
          path: 'chatbot',
          name: 'chatbot',
          component: ChatBot,
        },
        {
          path: 'algorithm',
          name: 'algorithm',
          component: Algorithm,
        },
        {
          path: 'community',
          name: 'community',
          component: Community,
        },
        {
          path: 'attendance',
          name: 'attendance',
          component: Attendance,
        },
        {
          path: 'evaluation',
          name: 'evaluation',
          component: Evaluation,
        },
        {
          path: 'schedule',
          name: 'schedule',
          component: Schedule,
        },
        {
          path: 'mypage',
          name: 'mypage',
          component: MyPage,
        },
        {
          path: 'code',
          name: 'code',
          component: CodeView,
        },
      ],
    },
  ],
})

/* --------------------------------------------------
 🔐 Auth Guard
 - 로그인 안 된 상태에서 보호된 페이지 접근 차단
 - 로그인 후 정상 페이지 이동
-------------------------------------------------- */
router.beforeEach((to, from, next) => {
  const auth = useAuth()

  // 🔒 로그아웃 상태면 어떤 이동이든 무조건 로그인 페이지
  if (!auth.isLoggedIn) {
    next({ name: 'login', replace: true })
    return
  }

  next()
})



export default router
