import { createRouter, createWebHistory } from 'vue-router'
import StudentRegister from '../views/StudentRegister.vue'
import Login from '../components/auth/Login.vue'
import Signup from '../components/auth/Signup.vue'
import CodeView from '../views/CodeView.vue'


import HomeView from '../views/HomeView.vue'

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
            path: '/code',
            name: 'codeView',
            component: CodeView
        },
    ]
})

export default router
