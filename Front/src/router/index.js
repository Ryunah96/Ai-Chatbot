import { createRouter, createWebHistory } from 'vue-router'
import StudentRegister from '../views/StudentRegister.vue'
import Login from '../components/auth/Login.vue'
import Signup from '../components/auth/Signup.vue'
import FindPassword from '../components/auth/FindPassword.vue'
import CodeView from '../views/CodeView.vue'

import HomeView from '../views/HomeView.vue'

// ChatBot을 Layout으로 감싼 페이지로 변경
import ChatBotView from '../views/ChatBotView.vue'

import MyPage from '../components/common/MyPage.vue'
import Attendance from '../components/academics/Attendance.vue'
import Evaluation from '../components/academics/Evaluation.vue'
import Algorithm from '../components/academics/Algorithm.vue'
import Schedule from '../components/academics/Schedule.vue'
import Community from '../components/community/Community.vue'

const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes: [
        {
            path: '/',
            name: 'home',
            component: HomeView
        },
        {
            path: '/register',
            name: 'register',
            component: StudentRegister
        },
        {
            path: '/login',
            name: 'login',
            component: Login
        },
        {
            path: '/signup',
            name: 'signup',
            component: Signup
        },
        {
            path: '/find-password',
            name: 'find-password',
            component: FindPassword
        },
        {
            path: '/code',
            name: 'codeView',
            component: CodeView
        },
        {
            path: '/chatbot',
            name: 'chatbot',
            component: ChatBotView  // ChatBot 대신 ChatBotView 사용
        },
        {
            path: '/mypage',
            name: 'mypage',
            component: MyPage
        },
        {
            path: '/attendance',
            name: 'attendance',
            component: Attendance
        },
        {
            path: '/evaluation',
            name: 'evaluation',
            component: Evaluation
        },
        {
            path: '/algorithm',
            name: 'algorithm',
            component: Algorithm
        },
        {
            path: '/schedule',
            name: 'schedule',
            component: Schedule
        },
        {
            path: '/community',
            name: 'community',
            component: Community
        },
    ]
})

export default router