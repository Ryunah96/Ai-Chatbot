<script setup lang="ts">
import { ref, shallowRef } from 'vue'
import { 
  Bot, 
  User, 
  CalendarCheck, 
  BarChart3, 
  Code, 
  Calendar, 
  Users, 
  Menu,
  X,
  Sparkles, 
  ArrowRight
} from 'lucide-vue-next'
import heroImage from '@/assets/hero_image.jpg'

import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '../../stores/auth'

const router = useRouter()
const { isLoggedIn, checkAuth } = useAuth()
const emit = defineEmits(['navigate-login'])

const mobileMenuOpen = ref(false)

onMounted(() => {
  checkAuth()
})

const handleLoginClick = () => {
    // If already logged in, maybe go to MyPage or Home?
    // User specifically asked for login button to go to login site if not logged in.
    // If logged in, the "Login" button usually changes to "Logout" or hidden, but for now strict to user request:
    router.push('/login')
}

const handleNavigation = (path: string) => {
  // Public routes that don't require login
  const publicRoutes = ['/signup', '/login', '/']

  if (publicRoutes.includes(path)) {
    router.push(path)
    return
  }

  // Protected routes check
  if (!isLoggedIn.value) {
    if (confirm('로그인이 필요한 서비스입니다. 로그인 페이지로 이동하시겠습니까?')) {
        router.push('/login')
    }
    return
  }

  router.push(path)
}

// Features data with icon components and routes
const features = shallowRef([
  {
    icon: Bot,
    title: 'AI 챗봇',
    description: '24시간 언제나 질문에 답변하는 스마트 AI 어시스턴트',
    gradient: 'from-blue-500 to-blue-600',
    route: '/chatbot'
  },
  {
    icon: User,
    title: '마이페이지',
    description: '개인화된 학습 대시보드와 프로필 관리',
    gradient: 'from-blue-600 to-blue-700',
    route: '/mypage'
  },
  {
    icon: CalendarCheck,
    title: '출결관리',
    description: '출석과 결석을 계산하고 관리해주는 서비스',
    gradient: 'from-blue-500 to-blue-600',
    route: '/attendance'
  },
  {
    icon: BarChart3,
    title: '평가관리',
    description: '성적 조회, 과제 제출 및 피드백 관리',
    gradient: 'from-blue-600 to-blue-700',
    route: '/evaluation'
  },
  {
    icon: Code,
    title: '알고리즘',
    description: '코딩 문제 풀이와 알고리즘 학습 도구',
    gradient: 'from-blue-500 to-blue-600',
    route: '/algorithm'
  },
  {
    icon: Calendar,
    title: '일정관리',
    description: '수업 일정, 과제 마감일을 한눈에 관리',
    gradient: 'from-blue-600 to-blue-700',
    route: '/schedule'
  },
  {
    icon: Users,
    title: '커뮤니티',
    description: '학생들과 소통하고 협업하는 공간',
    gradient: 'from-blue-500 to-blue-600',
    route: '/community'
  }
])
</script>

<template>
  <div class="landing-page">
    <!-- Header removed (Global Navbar used) -->

    <!-- Hero Section -->
    <section class="hero-section">
        <div class="container">
            <div class="hero-layout">
                <!-- Left Content -->
                <div class="hero-text-content">
                    <div class="badge">
                        차세대 학습 플랫폼
                    </div>
                    <h1 class="hero-title">
                        AI와 함께하는<br>
                        <span class="text-highlight">스마트 학습</span>
                    </h1>
                    <p class="hero-description">
                        AI 챗봇부터 출결관리, 평가관리까지 모든 학습 도구를 하나의 플랫폼에서 제공
                    </p>
                    <div class="hero-buttons">
                        <button v-if="!isLoggedIn" @click="handleNavigation('/signup')" class="btn-primary">
                            시작하기
                        </button>
                    </div>
                </div>

                <!-- Right Image -->
                <div class="hero-image-wrapper">
                    <div class="image-card">
                         <img :src="heroImage" 
                              alt="AI Platform" 
                              class="hero-img">
                    </div>
                    <div class="blur-effect"></div>
                </div>
            </div>
        </div>
    </section>

    <!-- Features Section -->
    <section class="features-section">
        <div class="container">
            <div class="section-header">
                <h2 class="section-title">모든 기능을 한곳에서</h2>
                <p class="section-subtitle">학습에 필요한 모든 도구를 통합 플랫폼에서 제공합니다</p>
            </div>

            <!-- Grid -->
            <div class="features-grid">
                <div v-for="(feature, index) in features" :key="index" 
                     class="feature-card">
                    <div class="icon-circle">
                      <component :is="feature.icon" class="feature-icon" icon-name="lucide-icon" />
                    </div>
                    <h3 class="card-title">{{ feature.title }}</h3>
                    <p class="card-desc">{{ feature.description }}</p>
                </div>
            </div>
        </div>
    </section>

  </div>
</template>

<style>
/* 
    ❗ Django Template -> Vue Migration Layout Fix
    
    1. Wrapper Strategy:
       All styles are nested under .landing-page to emulate a localized scope 
       without the limitations of Vue's 'scoped' attribute which caused style leakage issues.
    
    2. Layout Engine:
       Explicitly declared display: flex and display: grid properties.
       Avoided relying on implicit Tailwind classes appearing in the project, 
       as the build environment might lack the full CDN utility set.

    3. Viewport Stability:
       Enforced max-width: 100% on images to prevent vertical stretching.
       Defined clear breakpoints for the Hero (row) and Features (grid 4) to match the approved design.
*/

.landing-page {
    font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, system-ui, Roboto, sans-serif;
    background-color: #ffffff;
    min-height: 100vh;
    color: var(--text-body);
    line-height: 1.5;
}

/* Container Utility */
.landing-page .container {
    max-width: 1280px; /* max-w-7xl */
    margin-left: auto;
    margin-right: auto;
    padding-left: 1rem;
    padding-right: 1rem;
    width: 100%;
}

@media (min-width: 640px) { .landing-page .container { padding-left: 1.5rem; padding-right: 1.5rem; } }
@media (min-width: 1024px) { .landing-page .container { padding-left: 2rem; padding-right: 2rem; } }

/* Header */
.landing-page .header {
    position: relative; /* Static positioning */
    background-color: #ffffff;
    border-bottom: 1px solid #f3f4f6; /* gray-100 */
    height: 80px; /* h-20 */
    display: flex;
    align-items: center;
    z-index: 50;
}

.landing-page .header-content {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.landing-page .logo-wrapper {
    display: flex;
    align-items: center;
    gap: 0.5rem;
    cursor: pointer;
}

.landing-page .logo-text {
    font-size: 1.5rem; /* text-2xl */
    font-weight: 700;
    color: var(--text-title);
    letter-spacing: -0.025em;
}

.landing-page .nav-menu {
    display: none;
}

@media (min-width: 768px) {
    .landing-page .nav-menu {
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

.landing-page .nav-link:hover {
    color: var(--primary-blue);
    background-color: transparent;
    border: none;
    cursor: pointer;
}

.landing-page .btn-login {
    /* Extending .btn-primary logic manually since this is a scoped style block needing specificity or just rely on the class */
    /* Wait, I should adding the class in template and removing these styles or updating these styles to use var */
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

.landing-page .btn-login:hover {
    background-color: var(--primary-blue-hover);
}

.landing-page .mobile-menu-btn {
    display: block;
    padding: 0.5rem;
    background: none;
    border: none;
    cursor: pointer;
}
@media (min-width: 768px) {
    .landing-page .mobile-menu-btn { display: none; }
}

.landing-page .mobile-menu {
    border-top: 1px solid #f3f4f6;
    padding: 1rem;
    background: white;
    position: absolute;
    top: 100%;
    left: 0;
    right: 0;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
}
.landing-page .mobile-nav-link {
    display: block;
    padding: 0.75rem;
    font-size: 1rem;
    font-weight: 500;
    color: var(--text-body);
}

/* Hero Section */
.landing-page .hero-section {
    padding-top: 5rem; /* pt-20 */
    padding-bottom: 5rem; /* pb-20 */
    overflow: hidden;
}

.landing-page .hero-layout {
    display: grid;
    gap: 3rem;
    align-items: center;
}

/* Desktop: 2 Columns */
@media (min-width: 1024px) {
    .landing-page .hero-layout {
        grid-template-columns: repeat(2, 1fr);
    }
}

.landing-page .hero-text-content {
    text-align: center;
}
@media (min-width: 1024px) {
    .landing-page .hero-text-content { text-align: left; }
}

.landing-page .badge {
    display: inline-flex;
    align-items: center;
    padding: 0.375rem 1rem;
    background-color: var(--secondary-blue);
    color: var(--primary-blue-hover);
    border-radius: 9999px;
    font-size: 0.875rem;
    font-weight: 600;
    letter-spacing: 0.025em;
    margin-bottom: 2rem;
}

.landing-page .hero-title {
    font-size: 3rem; /* text-5xl */
    font-weight: 700;
    line-height: 1.25;
    color: var(--text-title);
    margin-bottom: 1rem;
}
@media (min-width: 1024px) {
    .landing-page .hero-title { font-size: 4rem; /* 64px */ }
}

.landing-page .text-highlight {
    color: var(--primary-blue);
}

.landing-page .hero-description {
    font-size: 1.25rem; /* text-xl */
    color: var(--text-muted);
    max-width: 32rem;
    margin: 0 auto 2rem;
    line-height: 1.625;
}
@media (min-width: 1024px) {
    .landing-page .hero-description { margin-left: 0; }
}

.landing-page .hero-buttons {
    display: flex;
    flex-direction: column;
    gap: 1rem;
    justify-content: center;
    padding-top: 0.5rem;
}
@media (min-width: 640px) {
    .landing-page .hero-buttons { flex-direction: row; }
}
@media (min-width: 1024px) {
    .landing-page .hero-buttons { justify-content: flex-start; }
}

.landing-page .btn-primary {
    /* Using global .btn-primary */
    padding: 1rem 2rem;
    font-size: 1.125rem;
    height: auto;
    width: auto;
}

.landing-page .btn-secondary {
    background-color: white;
    color: var(--text-muted);
    border: 1px solid var(--border-light);
    padding: 1rem 2rem;
    border-radius: 0.75rem;
    font-weight: 700;
    font-size: 1.125rem;
    transition: all 0.2s;
    cursor: pointer;
}
.landing-page .btn-secondary:hover {
    border-color: var(--primary-blue);
    color: var(--primary-blue);
}

.landing-page .hero-image-wrapper {
    position: relative;
    width: 100%;
}

.landing-page .image-card {
    position: relative;
    border-radius: 2rem;
    overflow: hidden;
    box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
    border: 4px solid rgba(255, 255, 255, 0.5);
    /* Strict Image Constraints */
    width: 100%;
    height: auto;
}

.landing-page .hero-img {
    width: 100%;
    height: auto;
    object-fit: cover;
    display: block;
    transform: scale(1);
    transition: transform 0.7s;
}
.landing-page .hero-img:hover {
    transform: scale(1.05);
}

.landing-page .blur-effect {
    position: absolute;
    inset: 0;
    z-index: -10;
    background-color: rgba(59, 130, 246, 0.2);
    filter: blur(100px);
    border-radius: 9999px;
    transform: translate(2.5rem, 2.5rem);
}

/* Features Section */
.landing-page .features-section {
    padding-top: 6rem;
    padding-bottom: 6rem;
    background-color: var(--bg-page);
}

.landing-page .section-header {
    text-align: center;
    margin-bottom: 4rem;
}

.landing-page .section-title {
    font-size: 2.25rem; /* text-4xl */
    font-weight: 700;
    color: var(--text-title);
    margin-bottom: 1rem;
}

.landing-page .section-subtitle {
    font-size: 1.25rem; /* text-xl */
    color: var(--text-muted);
}

/* Feature Grid - Explicit Grid System */
.landing-page .features-grid {
    display: grid;
    grid-template-columns: 1fr; /* Mobile: 1 col */
    gap: 1.5rem;
}

@media (min-width: 768px) {
    .landing-page .features-grid {
        grid-template-columns: repeat(2, 1fr); /* Tablet: 2 cols */
    }
}

@media (min-width: 1024px) {
    .landing-page .features-grid {
        grid-template-columns: repeat(4, 1fr); /* Desktop: 4 cols */
    }
}

.landing-page .feature-card {
    background-color: white;
    padding: 2rem;
    border-radius: var(--card-radius);
    border: 1px solid var(--border-light);
    box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
}

.landing-page .icon-circle {
    width: 3rem;
    height: 3rem;
    border-radius: 9999px;
    background-color: #eff6ff; /* blue-50 */
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: 1.5rem;
    transition: transform 0.2s;
}


.landing-page .feature-icon {
    width: 1.5rem;
    height: 1.5rem;
    color: var(--primary-blue);
}

.landing-page .card-title {
    font-weight: 700;
    font-size: 1.125rem;
    margin-bottom: 0.5rem;
    color: var(--text-title);
}

.landing-page .card-desc {
    font-size: 0.875rem;
    color: var(--text-muted);
    line-height: 1.625;
}

.landing-page .icon-sm {
    width: 1.5rem;
    height: 1.5rem;
}
</style>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Pretendard:wght@300;400;500;600;700;800&display=swap');

:deep(body) {
  font-family: 'Pretendard', -apple-system, BlinkMacSystemFont, system-ui, Roboto, sans-serif;
}
</style>
