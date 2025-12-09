<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import api from '../../api'
import { 
  MessageSquare, Heart, Bookmark, Eye, PenTool, 
  Search, ChevronLeft, MoreVertical, ThumbsUp 
} from 'lucide-vue-next'

const props = defineProps<{
  userData: any
}>()

// 상태 관리
const viewMode = ref<'list' | 'detail' | 'write'>('list')
const currentTab = ref('free') // free, info, hot, best, my, scrap
const articles = ref<any[]>([])
const currentArticle = ref<any>(null)
const isLoading = ref(false)

// 글쓰기 폼
const writeForm = ref({
  title: '',
  content: '',
  category: 'free',
  use_nickname: false
})

// 댓글 폼
const commentContent = ref('')
const commentUseNickname = ref(false)

// 탭 메뉴
const tabs = [
  { id: 'free', label: '🗣️ 자유게시판' },
  { id: 'info', label: '💡 정보게시판' },
  { id: 'hot', label: '🔥 HOT 게시판' },
  { id: 'best', label: '🏆 BEST 게시판' },
  { id: 'my', label: '📝 내가 쓴 글' },
  { id: 'scrap', label: '⭐ 스크랩' },
]

// 게시글 목록 불러오기
const fetchArticles = async () => {
  isLoading.value = true
  try {
    let params: any = {}
    
    if (['free', 'info'].includes(currentTab.value)) {
      params.category = currentTab.value
    } else {
      params.filter = currentTab.value
    }

    const response = await api.get('/community/articles/', { params })
    articles.value = response.data
  } catch (error) {
    console.error('Failed to fetch articles:', error)
  } finally {
    isLoading.value = false
  }
}

// 게시글 상세 보기
const openArticle = async (id: number) => {
  try {
    const response = await api.get(`/community/articles/${id}/`)
    currentArticle.value = response.data
    viewMode.value = 'detail'
  } catch (error) {
    console.error('Failed to load article:', error)
  }
}

// 게시글 작성
const submitArticle = async () => {
  if (!writeForm.value.title || !writeForm.value.content) return

  try {
    await api.post('/community/articles/', writeForm.value)
    alert('게시글이 등록되었습니다.')
    writeForm.value = { title: '', content: '', category: 'free', use_nickname: false }
    viewMode.value = 'list'
    fetchArticles()
  } catch (error) {
    console.error('Failed to post article:', error)
    alert('게시글 등록 실패')
  }
}

// 좋아요 토글
const toggleLike = async () => {
  if (!currentArticle.value) return
  try {
    const response = await api.post(`/community/articles/${currentArticle.value.id}/like/`)
    currentArticle.value.is_liked = response.data.liked
    currentArticle.value.like_count = response.data.count
  } catch (error) {
    console.error('Like error:', error)
  }
}

// 스크랩 토글
const toggleScrap = async () => {
  if (!currentArticle.value) return
  try {
    const response = await api.post(`/community/articles/${currentArticle.value.id}/scrap/`)
    currentArticle.value.is_scrapped = response.data.scrapped
    currentArticle.value.scrap_count = response.data.count
  } catch (error) {
    console.error('Scrap error:', error)
  }
}

// 댓글 작성
const submitComment = async () => {
  if (!commentContent.value.trim() || !currentArticle.value) return
  
  try {
    await api.post(`/community/articles/${currentArticle.value.id}/comments/`, {
      content: commentContent.value,
      use_nickname: commentUseNickname.value
    })
    commentContent.value = ''
    commentUseNickname.value = false
    // 상세 정보 새로고침 (댓글 포함)
    openArticle(currentArticle.value.id)
  } catch (error) {
    console.error('Comment error:', error)
  }
}

// 댓글 삭제
const deleteComment = async (commentId: number) => {
  if (!confirm('댓글을 삭제하시겠습니까?')) return
  try {
    await api.delete(`/community/comments/${commentId}/`)
    if (currentArticle.value) openArticle(currentArticle.value.id)
  } catch (error) {
    console.error('Failed to delete comment:', error)
  }
}

// 게시글 삭제
const deleteArticle = async () => {
  if (!confirm('정말 삭제하시겠습니까?')) return
  try {
    await api.delete(`/community/articles/${currentArticle.value.id}/`)
    viewMode.value = 'list'
    fetchArticles()
  } catch (error) {
    console.error('Delete article error:', error)
  }
}

// 탭 변경 시 목록 갱신
watch(currentTab, () => {
  viewMode.value = 'list'
  fetchArticles()
})

onMounted(() => {
  fetchArticles()
})
</script>

<template>
  <div class="h-full flex flex-col bg-gray-50 p-6">
    <!-- Header -->
    <div class="flex justify-between items-center mb-6">
      <h2 class="text-2xl font-bold text-gray-800 flex items-center gap-2">
        📢 커뮤니티
      </h2>
      <button 
        v-if="viewMode === 'list'"
        @click="viewMode = 'write'"
        class="bg-[#3396F4] text-white px-4 py-2 rounded-lg hover:bg-[#1976D2] transition-colors flex items-center gap-2 font-medium shadow-sm"
      >
        <PenTool size="18" /> 글쓰기
      </button>
      <button 
        v-else
        @click="viewMode = 'list'"
        class="bg-gray-200 text-gray-700 px-4 py-2 rounded-lg hover:bg-gray-300 transition-colors flex items-center gap-2 font-medium"
      >
        <ChevronLeft size="18" /> 목록으로
      </button>
    </div>

    <!-- Main Content -->
    <div class="flex-1 flex gap-6 overflow-hidden">
      
      <!-- Sidebar Tabs (Left) -->
      <div v-if="viewMode === 'list'" class="w-64 flex-shrink-0">
        <div class="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
          <button
            v-for="tab in tabs"
            :key="tab.id"
            @click="currentTab = tab.id"
            class="w-full text-left px-5 py-4 font-medium transition-all flex items-center justify-between group"
            :class="currentTab === tab.id ? 'bg-blue-50 text-[#3396F4] border-r-4 border-[#3396F4]' : 'text-gray-600 hover:bg-gray-50'"
          >
            {{ tab.label }}
          </button>
        </div>
      </div>

      <!-- Article List -->
      <div v-if="viewMode === 'list'" class="flex-1 bg-white rounded-xl shadow-sm border border-gray-200 flex flex-col overflow-hidden">
        
        <!-- List Header -->
        <div class="p-4 border-b border-gray-100 flex justify-between items-center bg-gray-50">
          <span class="text-sm text-gray-500 font-medium">총 {{ articles.length }}개의 글</span>
          <div class="relative">
            <Search class="absolute left-3 top-2.5 text-gray-400" size="16" />
            <input 
              type="text" 
              placeholder="검색..." 
              class="pl-9 pr-4 py-2 text-sm bg-white border border-gray-200 rounded-lg focus:outline-none focus:border-[#3396F4] w-64"
            >
          </div>
        </div>

        <!-- List Body -->
        <div class="flex-1 overflow-y-auto">
          <div v-if="isLoading" class="p-10 text-center text-gray-400">
            로딩 중...
          </div>
          <div v-else-if="articles.length === 0" class="p-10 text-center text-gray-400">
            게시글이 없습니다. 첫 번째 글을 작성해보세요!
          </div>
          <div v-else>
            <div 
              v-for="article in articles" 
              :key="article.id"
              @click="openArticle(article.id)"
              class="p-5 border-b border-gray-100 hover:bg-blue-50 cursor-pointer transition-colors group"
            >
              <div class="flex justify-between items-start mb-2">
                <span class="inline-block px-2 py-1 text-xs font-semibold rounded bg-gray-100 text-gray-600 mb-1">
                  {{ article.category === 'free' ? '🗣️ 자유' : '💡 정보' }}
                </span>
                <span class="text-xs text-gray-400">{{ new Date(article.created_at).toLocaleDateString() }}</span>
              </div>
              <h3 class="text-lg font-bold text-gray-800 mb-2 group-hover:text-[#3396F4] transition-colors">
                {{ article.title }}
              </h3>
              <div class="flex items-center gap-4 text-xs text-gray-500">
                <span class="flex items-center gap-1"><span class="font-medium text-gray-700">{{ article.student_name }}</span></span>
                <div class="flex items-center gap-3 ml-auto">
                  <span class="flex items-center gap-1"><Eye size="14"/> {{ article.views }}</span>
                  <span class="flex items-center gap-1 text-red-400"><Heart size="14"/> {{ article.like_count }}</span>
                  <span class="flex items-center gap-1 text-blue-400"><MessageSquare size="14"/> {{ article.comment_count }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Article Detail -->
      <div v-else-if="viewMode === 'detail' && currentArticle" class="flex-1 bg-white rounded-xl shadow-lg border border-gray-200 flex flex-col overflow-hidden max-w-4xl mx-auto w-full">
        <div class="flex-1 overflow-y-auto p-8">
          <!-- Article Header -->
          <div class="mb-6 border-b border-gray-100 pb-6">
            <div class="flex items-center gap-2 mb-3">
              <span class="px-2.5 py-1 text-xs font-bold rounded-full bg-blue-100 text-blue-600">
                {{ currentArticle.category === 'free' ? '자유' : '정보' }}
              </span>
              <span class="text-sm text-gray-500">{{ new Date(currentArticle.created_at).toLocaleString() }}</span>
            </div>
            <h1 class="text-2xl font-bold text-gray-900 mb-4">{{ currentArticle.title }}</h1>
            <div class="flex justify-between items-center">
              <div class="flex items-center gap-3">
                <div class="w-10 h-10 rounded-full bg-gray-200 flex items-center justify-center text-lg font-bold text-gray-500">
                  {{ currentArticle.student_name[0] }}
                </div>
                <div>
                  <p class="text-sm font-bold text-gray-800">{{ currentArticle.student_name }}</p>
                  <p class="text-xs text-gray-500">조회 {{ currentArticle.views }}</p>
                </div>
              </div>
              
              <!-- 작성자 본인일 때만 표시 -->
              <div v-if="currentArticle.is_author" class="flex gap-2">
                <button @click="deleteArticle" class="text-sm text-red-500 hover:text-red-700 font-medium px-3 py-1.5 rounded hover:bg-red-50 transition-colors">삭제</button>
              </div>
            </div>
          </div>

          <!-- Article Content -->
          <div class="prose max-w-none mb-10 text-gray-800 whitespace-pre-wrap leading-relaxed">
            {{ currentArticle.content }}
          </div>

          <!-- Interaction Buttons -->
          <div class="flex justify-center gap-4 mb-10">
            <button 
              @click="toggleLike"
              class="flex flex-col items-center justify-center w-20 h-20 rounded-full border-2 transition-all gap-1"
              :class="currentArticle.is_liked ? 'border-red-500 bg-red-50 text-red-500' : 'border-gray-200 text-gray-400 hover:border-red-300 hover:text-red-300'"
            >
              <Heart :fill="currentArticle.is_liked ? 'currentColor' : 'none'" size="28" />
              <span class="text-xs font-bold">{{ currentArticle.like_count }}</span>
            </button>
            <button 
              @click="toggleScrap"
              class="flex flex-col items-center justify-center w-20 h-20 rounded-full border-2 transition-all gap-1"
              :class="currentArticle.is_scrapped ? 'border-yellow-400 bg-yellow-50 text-yellow-500' : 'border-gray-200 text-gray-400 hover:border-yellow-300 hover:text-yellow-300'"
            >
              <Bookmark :fill="currentArticle.is_scrapped ? 'currentColor' : 'none'" size="28" />
              <span class="text-xs font-bold">{{ currentArticle.scrap_count }}</span>
            </button>
          </div>

          <!-- Comments Section -->
          <div class="bg-gray-50 rounded-xl p-6">
            <h3 class="font-bold text-gray-800 mb-4 flex items-center gap-2">
              <MessageSquare size="18" /> 댓글 {{ currentArticle.comments.length }}
            </h3>
            
            <!-- Comment Form -->
            <div class="mb-8">
              <div class="flex gap-3 mb-2">
                <input 
                  v-model="commentContent"
                  @keyup.enter="submitComment"
                  type="text" 
                  placeholder="댓글을 입력하세요..." 
                  class="flex-1 px-4 py-3 rounded-lg border border-gray-200 focus:outline-none focus:border-[#3396F4] text-sm"
                >
                <button 
                  @click="submitComment"
                  class="px-5 py-3 bg-[#3396F4] text-white rounded-lg hover:bg-[#1976D2] font-medium text-sm shadow-sm"
                >
                  등록
                </button>
              </div>
              <label class="flex items-center gap-2 cursor-pointer ml-1">
                <input 
                  type="checkbox" 
                  v-model="commentUseNickname"
                  class="w-3.5 h-3.5 text-[#3396F4] border-gray-300 rounded focus:ring-[#3396F4]"
                >
                <span class="text-xs text-gray-500">닉네임으로 작성</span>
              </label>
            </div>

            <!-- Comments List -->
            <div class="space-y-4">
              <div 
                v-for="comment in currentArticle.comments" 
                :key="comment.id" 
                class="bg-white p-4 rounded-lg border border-gray-100 shadow-sm"
              >
                <div class="flex justify-between items-start mb-1">
                  <span class="font-bold text-sm text-gray-800">{{ comment.student_name }}</span>
                  <div class="flex items-center gap-2">
                    <span class="text-xs text-gray-400">{{ new Date(comment.created_at).toLocaleDateString() }}</span>
                    <button 
                      v-if="comment.is_author" 
                      @click="deleteComment(comment.id)"
                      class="text-xs text-gray-300 hover:text-red-500"
                    >
                      삭제
                    </button>
                  </div>
                </div>
                <p class="text-sm text-gray-600">{{ comment.content }}</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Write Form -->
      <div v-else-if="viewMode === 'write'" class="flex-1 bg-white rounded-xl shadow-lg border border-gray-200 p-8 max-w-4xl mx-auto w-full flex flex-col">
        <h2 class="text-xl font-bold text-gray-800 mb-6">✏️ 새 글 작성하기</h2>
        <div class="flex flex-col gap-4 flex-1">
          <div class="flex gap-4">
            <select 
              v-model="writeForm.category"
              class="w-40 px-4 py-3 rounded-lg border border-gray-200 focus:outline-none focus:border-[#3396F4] bg-white font-medium text-gray-600"
            >
              <option value="free">🗣️ 자유게시판</option>
              <option value="info">💡 정보게시판</option>
            </select>
            <input 
              v-model="writeForm.title"
              type="text" 
              placeholder="제목을 입력하세요" 
              class="flex-1 px-4 py-3 rounded-lg border border-gray-200 focus:outline-none focus:border-[#3396F4] font-medium"
            >
          </div>
          <textarea 
            v-model="writeForm.content"
            placeholder="내용을 입력하세요..." 
            class="flex-1 p-4 rounded-lg border border-gray-200 focus:outline-none focus:border-[#3396F4] resize-none"
          ></textarea>
          <div class="flex justify-between items-center pt-2">
            <label class="flex items-center gap-2 cursor-pointer">
              <input 
                type="checkbox" 
                v-model="writeForm.use_nickname"
                class="w-4 h-4 text-[#3396F4] border-gray-300 rounded focus:ring-[#3396F4]"
              >
              <span class="text-sm text-gray-600">닉네임으로 작성</span>
            </label>
            <button 
              @click="submitArticle"
              class="px-8 py-3 bg-[#3396F4] text-white rounded-lg hover:bg-[#1976D2] font-bold shadow-md transform hover:translate-y-[-1px] transition-all"
            >
              작성 완료
            </button>
          </div>
        </div>
      </div>
      
    </div>
  </div>
</template>

<style scoped>
/* 커스텀 스크롤바 */
::-webkit-scrollbar {
  width: 6px;
}
::-webkit-scrollbar-track {
  background: transparent;
}
::-webkit-scrollbar-thumb {
  background: #E2E8F0;
  border-radius: 3px;
}
::-webkit-scrollbar-thumb:hover {
  background: #CBD5E0;
}
</style>
