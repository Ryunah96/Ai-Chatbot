<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useChat } from '../../stores/chat'
import { 
  MessageSquare, 
  Plus, 
  Trash2, 
  Clock,
  ChevronLeft,
  ChevronRight
} from 'lucide-vue-next'

interface LayoutProps {
  currentPage: string 
  onNavigate: (page: string) => void 
  userData: any 
  onLogout: () => void 
}

const props = defineProps<LayoutProps>()
const router = useRouter()
const { sessions, currentSessionId, fetchSessions, setSessionId, deleteSession } = useChat()

const isSidebarCollapsed = ref(false)

onMounted(() => {
  fetchSessions()
})

const handleNavigate = (id: string) => {
  props.onNavigate(id)
}

const startNewChat = () => {
    setSessionId('')
    props.onNavigate('chatbot')
}

const selectSession = (sessionId: string) => {
    setSessionId(sessionId)
    props.onNavigate('chatbot')
}
</script>

<template>
  <div class="layout-container">
    <!-- 사이드바: AI 챗봇 페이지에서만 표시 -->
    <aside 
      v-if="props.currentPage === 'chatbot'"
      class="sidebar"
      :class="{ 'sidebar-collapsed': isSidebarCollapsed }"
    >
      <!-- 펼쳐진 상태 -->
      <div v-if="!isSidebarCollapsed" class="sidebar-expanded">
        <!-- 새 채팅 버튼 -->
        <div class="new-chat-section">
          <button 
            @click="startNewChat"
            class="new-chat-button"
          >
            <Plus :size="18" />
            <span class="button-text">새 채팅</span>
          </button>
        </div>

        <!-- 최근 대화 기록 헤더 -->
        <div class="section-header">
          <Clock :size="12" />
          <span>최근 대화 기록</span>
        </div>

        <!-- 세션 목록 -->
        <nav class="session-list">
          <div 
            v-for="session in sessions" 
            :key="session.session_id"
            @click="selectSession(session.session_id)"
            class="session-item"
            :class="{ 'session-active': currentSessionId === session.session_id }"
          >
            <MessageSquare :size="16" class="session-icon" />
            <p class="session-title">
              {{ session.last_query || session.first_query || '새 대화' }}
            </p>
            <button 
              @click.stop="deleteSession(session.session_id)"
              class="delete-button"
            >
              <Trash2 :size="14" />
            </button>
          </div>
        </nav>

        <!-- 하단 프로필 -->
        <div class="profile-section">
          <div class="profile-info">
            <div class="profile-avatar">
              {{ props.userData.name ? props.userData.name[0] : 'U' }}
            </div>
            <div class="profile-name">
              <p>{{ props.userData.name }}</p>
            </div>
          </div>
          <button 
            @click="isSidebarCollapsed = true"
            class="collapse-button"
          >
            <ChevronLeft :size="20" />
          </button>
        </div>
      </div>

      <!-- 접힌 상태 -->
      <div v-else class="sidebar-icon-mode">
        <div style="flex: 1;"></div>
        <button 
          @click="isSidebarCollapsed = false" 
          class="icon-button expand-icon"
          title="사이드바 열기"
        >
          <ChevronRight :size="20" />
        </button>
      </div>
    </aside>

    <!-- 메인 컨텐츠 -->
    <main 
<<<<<<< HEAD
      class="layout-main"
      :class="{ 'main-chatbot': props.currentPage === 'chatbot' }"
=======
      class="layout-main-content"
      :class="{ 'layout-main-chatbot': props.currentPage === 'chatbot' }"
>>>>>>> ryun_ver2
    >
      <div 
        class="content-wrapper"
        :class="{ 'content-chatbot': props.currentPage === 'chatbot' }"
      >
        <slot />
      </div>
    </main>
  </div>
</template>

<style scoped>
/* 레이아웃 컨테이너 */
.layout-container {
  display: flex;
  flex: 1;
  min-height: 0;
  background-color: white;
}

/* ===== 사이드바 ===== */
.sidebar {
  background-color: #F9FAFB;
  border-right: 1px solid #E5E7EB;
  transition: width 0.3s ease-in-out;
  display: flex;
  flex-direction: column;
  z-index: 20;
  flex-shrink: 0;
  width: 288px;
}

.sidebar-collapsed {
  width: 80px;
}

/* 펼쳐진 사이드바 */
.sidebar-expanded {
  display: flex;
  flex-direction: column;
  height: 100%;
  overflow: hidden;
  padding-top: 1rem;
}

/* 새 채팅 버튼 영역 */
.new-chat-section {
  padding: 1rem;
  flex-shrink: 0;
}

.new-chat-button {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.75rem;
  padding: 0.75rem 1rem;
  background-color: #3B82F6;
  color: white;
  border: none;
  border-radius: 0.75rem;
  font-weight: 700;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.new-chat-button:hover {
  background-color: #2563EB;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.button-text {
  white-space: nowrap;
}

/* 섹션 헤더 */
.section-header {
  padding: 0.5rem 1.5rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 11px;
  font-weight: 700;
  color: #9CA3AF;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  flex-shrink: 0;
}

/* 세션 목록 */
.session-list {
  flex: 1;
  overflow-y: auto;
  padding: 0.25rem 0.75rem;
  min-height: 0;
}

.session-list::-webkit-scrollbar {
  display: none;
}

.session-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.625rem 1rem;
  border-radius: 0.75rem;
  cursor: pointer;
  transition: all 0.2s;
  margin-bottom: 0.25rem;
  color: #4B5563;
  position: relative;
}

.session-item:hover {
  background-color: rgba(229, 231, 235, 0.5);
}

.session-active {
  background-color: #EFF6FF;
  color: #3B82F6;
}

.session-icon {
  flex-shrink: 0;
  opacity: 0.5;
}

.session-active .session-icon {
  opacity: 1;
}

.session-title {
  flex: 1;
  font-size: 14px;
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.delete-button {
  opacity: 0;
  padding: 0.25rem;
  color: #9CA3AF;
  background: none;
  border: none;
  cursor: pointer;
  transition: all 0.2s;
}

.session-item:hover .delete-button {
  opacity: 1;
}

.delete-button:hover {
  color: #EF4444;
}

/* 프로필 섹션 */
.profile-section {
  padding: 1rem;
  border-top: 1px solid #E5E7EB;
  background-color: #F9FAFB;
  margin-top: auto;
  flex-shrink: 0;
}

.profile-info {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0 0.5rem;
  margin-bottom: 1rem;
}

.profile-avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background-color: #3B82F6;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: 700;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.profile-name {
  flex: 1;
  min-width: 0;
}

.profile-name p {
  font-size: 14px;
  font-weight: 700;
  color: #111827;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.collapse-button {
  width: 100%;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #9CA3AF;
  background: none;
  border: none;
  border-radius: 0.5rem;
  cursor: pointer;
  transition: all 0.2s;
}

.collapse-button:hover {
  color: #4B5563;
  background-color: #F3F4F6;
}

/* 접힌 상태 아이콘 모드 */
.sidebar-icon-mode {
  display: flex;
  flex-direction: column;
  align-items: center;
  height: 100%;
  padding-bottom: 1rem;
}

.icon-button {
  padding: 0.75rem;
  border: none;
  border-radius: 0.75rem;
  cursor: pointer;
  transition: all 0.2s;
  display: flex;
  align-items: center;
  justify-content: center;
}

.new-chat-icon {
  background-color: #3B82F6;
  color: white;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  margin-bottom: 1.5rem;
}

.new-chat-icon:hover {
  background-color: #2563EB;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.expand-icon {
  background: none;
  color: #9CA3AF;
}

.expand-icon:hover {
  color: #3B82F6;
}

/* ===== 메인 컨텐츠 ===== */
<<<<<<< HEAD
.layout-main {
=======
.layout-main-content {
>>>>>>> ryun_ver2
  flex: 1;
  background-color: white;
  position: relative;
  display: flex;
  flex-direction: column;
<<<<<<< HEAD
  padding: 0;
  overflow: hidden;
}

.main-chatbot {
=======

  /* ✅ 헤더 높이만큼 아래로 밀기 - App.vue에서 처리하므로 제거 */
  /* padding-top: 64px; */
}


.layout-main-chatbot {
>>>>>>> ryun_ver2
  overflow: hidden;
}

.content-wrapper {
  flex: 1;
<<<<<<< HEAD
  padding: 1.5rem 2rem;
  min-height: 0;
=======
  padding: 0 2rem 1.5rem 2rem;
>>>>>>> ryun_ver2
}

.content-chatbot {
  padding: 0;
  margin: 0;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  height: 100%;
}
</style>