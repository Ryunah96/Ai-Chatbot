import { createRouter, createWebHistory } from 'vue-router'
import StudentRegister from '../views/StudentRegister.vue'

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
        }
    ]
})

export default router
