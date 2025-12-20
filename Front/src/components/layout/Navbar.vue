<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '../../stores/auth'
import { Menu, X } from 'lucide-vue-next'

const router = useRouter()
const { isLoggedIn, logout } = useAuth()
const mobileMenuOpen = ref(false)

const handleNavigation = (path: string) => {
  const publicRoutes = ['/signup', '/login', '/']

  if (publicRoutes.includes(path)) {
    router.push(path)
    mobileMenuOpen.value = false
    return
  }

  if (!isLoggedIn.value) {
    if (confirm('로그인이 필요한 서비스입니다. 로그인 페이지로 이동하시겠습니까?')) {
        router.push('/login')
    }
    mobileMenuOpen.value = false
    return
  }

  router.push(path)
  mobileMenuOpen.value = false
}

const handleAuthAction = () => {
    if (isLoggedIn.value) {
        if(confirm('로그아웃 하시겠습니까?')) {
            logout()
            router.push('/')
        }
    } else {
        router.push('/login')
    }
}

const navItems = [
  { title: 'AI챗봇', route: '/chatbot' },
  { title: '마이페이지', route: '/mypage' },
  { title: '출결관리', route: '/attendance' },
  { title: '평가관리', route: '/evaluation' },
  { title: '알고리즘', route: '/algorithm' },
  { title: '일정관리', route: '/schedule' },
  { title: '커뮤니티', route: '/community' },
]

</script>

<template>
    <header class="header fixed top-0 left-0 right-0">
        <div class="container header-content">
            <!-- Logo -->
            <router-link to="/?page=landing" class="logo-wrapper">
                <span class="logo-text">SSAFY ALPHA</span>
            </router-link>

            <!-- Navigation Menu (Restored for Top Nav) -->
            <nav class="nav-menu">
                <a v-for="item in navItems" :key="item.title" 
                   href="#" @click.prevent="handleNavigation(item.route)" 
                   class="nav-link">
                   {{ item.title }}
                </a>
            </nav>

            <!-- Login/Logout Button -->
            <div class="login-wrapper">
                <button @click="handleAuthAction" class="btn-login">
                    {{ isLoggedIn ? '로그아웃' : '로그인' }}
                </button>
            </div>
        </div>
    </header>
</template>

<style>
/* 
    Navbar Styles - Ported from LandingPage.vue to ensure 100% consistency 
    Namespace: .header (scoped roughly via structure, but using explicit classes for safety)
*/
.header {
    font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, system-ui, Roboto, sans-serif;
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    background-color: #ffffff;
    border-bottom: 1px solid #f3f4f6; /* gray-100 */
    height: 80px; /* h-20 */
    display: flex;
    align-items: center;
    z-index: 50;
}

.header-content {
    display: flex;
    justify-content: space-between;
    align-items: center;
    width: 100%;
    max-width: 1280px;
    margin: 0 auto;
    padding: 0 1rem;
}
@media (min-width: 640px) { .header-content { padding-left: 1.5rem; padding-right: 1.5rem; } }
@media (min-width: 1024px) { .header-content { padding-left: 2rem; padding-right: 2rem; } }


.logo-wrapper {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    cursor: pointer;
}

.logo-text {
    font-size: 1.5rem; /* text-2xl */
    font-weight: 700;
    color: var(--text-title);
    letter-spacing: -0.025em;
    text-decoration: none;
}

.nav-menu {
    display: none;
}

@media (min-width: 768px) {
    .nav-menu {
        display: flex;
        flex: 1;
        justify-content: center;
        align-items: center;
        gap: 2rem;
        font-size: 15px;
        font-weight: 500;
        color: var(--text-muted);
    }
}

.nav-link:hover {
    color: var(--primary-blue);
    transition: color 0.2s;
}

.btn-login {
    background-color: var(--primary-blue);
    color: white;
    padding: 0.625rem 1.5rem;
    border-radius: 0.5rem;
    font-size: 15px;
    font-weight: 700;
    box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
    transition: all 0.2s;
    border: none;
    cursor: pointer;
}

.btn-login:hover {
    background-color: var(--primary-blue-hover);
}

.mobile-menu-btn {
    display: block;
    padding: 0.5rem;
    background: none;
    border: none;
    cursor: pointer;
}
@media (min-width: 768px) {
    .mobile-menu-btn { display: none; }
}

.mobile-menu {
    border-top: 1px solid #f3f4f6;
    padding: 1rem;
    background: white;
    position: absolute;
    top: 100%;
    left: 0;
    right: 0;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    z-index: 50;
}
.mobile-nav-link {
    display: block;
    padding: 0.75rem;
    font-size: 1rem;
    font-weight: 500;
    color: var(--text-body);
}

.icon-sm {
    width: 1.5rem;
    height: 1.5rem;
}
</style>
