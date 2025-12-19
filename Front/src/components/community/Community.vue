<!-- // ---------------------------------------------------------
//
// 📌 Community.vue — SSAFY 학생 커뮤니티 게시판 컴포넌트
//
// 기능 요약:
// - 자유/정보 게시판 + HOT/BEST/내 글/스크랩 탭 형태 커뮤니티
// - 게시글 목록 조회 / 상세 조회 / 작성 / 삭제
// - 좋아요 / 스크랩 토글
// - 댓글 작성 / 삭제
// - 닉네임 기반 작성 옵션 제공
//
// 화면 구조:
// - 좌측: 게시판 탭(자유, 정보, HOT, BEST, 내 글, 스크랩)
// - 중앙: 게시글 목록 or 상세 보기 or 글쓰기 폼
//
// --------------------------------------------------------- -->

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import api from '../../api'
import { 
  MessageSquare, Heart, Bookmark, Eye, PenTool, 
  Search, ChevronLeft, MoreVertical, ThumbsUp 
} from 'lucide-vue-next'


// 부모로부터 전달받는 사용자 정보 (필요 시 닉네임/권한 등 활용 가능)
const props = defineProps<{
  userData: any
}>()

// ---------------------------------------------------------
// 🔹 상태 관리 (viewMode, 탭, 목록, 상세, 로딩 상태)
// ---------------------------------------------------------


// 현재 화면 모드: 
// - 'list'   : 게시글 목록 화면
// - 'detail' : 게시글 상세 화면
// - 'write'  : 글쓰기 화면
const viewMode = ref<'list' | 'detail' | 'write'>('list')

// 현재 선택된 탭: free, info, hot, best, my, scrap
const currentTab = ref('free')

// 게시글 목록 데이터
const articles = ref<any[]>([])

// 현재 상세 조회 중인 게시글 데이터
const currentArticle = ref<any>(null)

// API 요청 로딩 상태
const isLoading = ref(false)

// ---------------------------------------------------------
// 🔹 글쓰기 폼 상태 (writeForm)
// ---------------------------------------------------------
interface WriteForm {
  title: string
  content: string
  category: string
  use_nickname: boolean
  image: File | null
}

const writeForm = ref<WriteForm>({
  title: '', // 게시글 제목
  content: '', // 게시글 내용
  category: 'free', // 게시글 카테고리: 'free' | 'info'
  use_nickname: false, // 닉네임 사용 여부 (true면 닉네임으로 작성)
  image: null
})

const handleImageUpload = (event: Event) => {
  const target = event.target as HTMLInputElement
  if (target.files && target.files[0]) {
    writeForm.value.image = target.files[0]
  }
}

// 댓글 작성 폼 상태
const commentContent = ref('')
const commentUseNickname = ref(false)

// 커뮤니티 탭 목록 정의
// id: 내부 필터용 키
// label: UI에 표시되는 이름/이모지
const tabs = [
  { id: 'free', label: '🗣️ 자유게시판' },
  { id: 'info', label: '💡 정보게시판' },
  { id: 'hot', label: '🔥 HOT 게시판' },
  { id: 'best', label: '🏆 BEST 게시판' },
  { id: 'my', label: '📝 내가 쓴 글' },
  { id: 'scrap', label: '⭐ 스크랩' },
]

// 게시글 목록 불러오기 (GET /community/articles/) -> 탭 상태(currentTab)에 따라 category 또는 filter 파라미터 전달
const fetchArticles = async () => {
  isLoading.value = true
  try {
    let params: any = {}
    

    // 자유/정보 게시판 → category로 필터
    if (['free', 'info'].includes(currentTab.value)) {
      params.category = currentTab.value
    } 
      // 그 외(HOT/BEST/내글/스크랩) → filter로 필터
      else {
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
// 게시글 상세 보기 (GET /community/articles/{id}/)
//   - currentArticle에 상세 데이터 저장
//   - viewMode를 'detail'로 전환
const openArticle = async (id: number) => {
  try {
    const response = await api.get(`/community/articles/${id}/`)
    currentArticle.value = response.data
    viewMode.value = 'detail'
  } catch (error) {
    console.error('Failed to load article:', error)
  }
}

// 게시글 작성 (POST /community/articles/)
//   - 제목/내용 검증 후 서버에 등록
//   - 성공 시 알림, 폼 초기화, 목록 화면으로 전환 + 리스트 재로딩
const submitArticle = async () => {
  // 제목 혹은 내용이 비어있으면 전송하지 않음
  if (!writeForm.value.title || !writeForm.value.content) {
    alert('제목과 내용을 입력해주세요.')
    return
  }

  try {
    const formData = new FormData()
    formData.append('title', writeForm.value.title)
    formData.append('content', writeForm.value.content)
    formData.append('category', writeForm.value.category)
    formData.append('use_nickname', writeForm.value.use_nickname.toString())
    
    if (writeForm.value.image) {
      formData.append('image', writeForm.value.image)
    }

    await api.post('/community/articles/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })

    alert('게시글이 등록되었습니다.')

    // 폼 초기화
    writeForm.value = { title: '', content: '', category: 'free', use_nickname: false, image: null }
    // 목록 화면으로 전환
    viewMode.value = 'list'
    // 최신 목록 재조회
    fetchArticles()
  } catch (error) {
    console.error('Failed to post article:', error)
    alert('게시글 등록 실패')
  }
}

// 좋아요 토글 (POST /community/articles/{id}/like/)
//   - 현재 상세 게시글 기준으로 좋아요 상태 + 카운트 업데이트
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

// 스크랩 토글 (POST /community/articles/{id}/scrap/)
//   - 현재 상세 게시글 기준으로 스크랩 상태 + 카운트 업데이트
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

// 댓글 작성 (POST /community/articles/{id}/comments/)
//   - 댓글 내용 + 닉네임 사용 여부 전송
//   - 성공 후 댓글 입력 초기화 + 게시글 상세 재로딩
const submitComment = async () => {
  if (!commentContent.value.trim() || !currentArticle.value) return
  
  try {
    await api.post(`/community/articles/${currentArticle.value.id}/comments/`, {
      content: commentContent.value,
      use_nickname: commentUseNickname.value
    })

    // 댓글 입력 폼 초기화
    commentContent.value = ''
    commentUseNickname.value = false
    // 최신 댓글 상태를 보기 위해 상세 정보 다시 불러오기
    openArticle(currentArticle.value.id)
  } catch (error) {
    console.error('Comment error:', error)
  }
}

// 댓글 삭제 (DELETE /community/comments/{id}/)
//   - 본인이 작성한 댓글만 삭제 버튼 노출 (템플릿에서 is_author로 제어)
//   - 삭제 후 현 게시글 상세 정보 재로딩
const deleteComment = async (commentId: number) => {
  if (!confirm('댓글을 삭제하시겠습니까?')) return
  try {
    await api.delete(`/community/comments/${commentId}/`)
    if (currentArticle.value) openArticle(currentArticle.value.id)
  } catch (error) {
    console.error('Failed to delete comment:', error)
  }
}

// 게시글 삭제 (DELETE /community/articles/{id}/)
//   - 작성자 본인일 때만 삭제 버튼 노출
//   - 삭제 후 목록 화면으로 전환 및 리스트 재로딩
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

// 탭 변경 감지 (watch)
//   - currentTab이 변경될 때마다 viewMode를 'list'로 돌리고 새로 목록을 불러옴
watch(currentTab, () => {
  viewMode.value = 'list'
  fetchArticles()
})

// 컴포넌트 마운트 시 초기 데이터 로드
onMounted(() => {
  fetchArticles()
})
</script>

<template>
  <div class="h-full flex flex-col bg-gray-50 p-6">
    <!-- 상단 헤더 (제목 + '글쓰기' / '목록으로' 버튼) -->
    <div class="flex justify-between items-center mb-6">
      <h2 class="text-2xl font-bold text-gray-800 flex items-center gap-2">
        📢 커뮤니티
      </h2>

      <!-- 목록 화면일 때: '글쓰기' 버튼 -->
      <button 
        v-if="viewMode === 'list'"
        @click="viewMode = 'write'"
        class="bg-[#3396F4] text-white px-4 py-2 rounded-lg hover:bg-[#1976D2] transition-colors flex items-center gap-2 font-medium shadow-sm"
      >
        <PenTool size="18" /> 글쓰기
      </button>

      <!-- 상세/글쓰기 화면일 때: '목록으로' 버튼 -->
      <button 
        v-else
        @click="viewMode = 'list'"
        class="bg-gray-200 text-gray-700 px-4 py-2 rounded-lg hover:bg-gray-300 transition-colors flex items-center gap-2 font-medium"
      >
        <ChevronLeft size="18" /> 목록으로
      </button>
    </div>

    <!-- 메인 영역 (좌측 탭 + 우측 내용) -->
    <div class="flex-1 flex gap-6 overflow-hidden">
      
      <!-- ░ Left: 게시판 탭 리스트 (list 모드에서만 보임) ░ -->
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

      <!-- ░ Right: 게시글 목록 화면 ░ -->
      <div v-if="viewMode === 'list'" class="flex-1 bg-white rounded-xl shadow-sm border border-gray-200 flex flex-col overflow-hidden">
        
        <!-- 목록 상단: 총 개수 + (UI전용) 검색창 -->
        <div class="p-4 border-b border-gray-100 flex justify-between items-center bg-gray-50">
          <span class="text-sm text-gray-500 font-medium">총 {{ articles.length }}개의 글</span>

          <!-- 검색 입력 (현재 필터링 기능은 없음, UI용) -->
          <div class="flex items-center bg-white border border-gray-200 rounded-lg px-3 py-2 w-64 focus-within:border-[#3396F4] focus-within:ring-1 focus-within:ring-[#3396F4] transition-all">
            <Search class="text-gray-400 mr-2 flex-shrink-0" size="16" />
            <input 
              type="text" 
              placeholder="검색..." 
              class="bg-transparent border-none outline-none text-sm w-full placeholder-gray-400"
            >
          </div>
        </div>

        <!-- 목록 본문 -->
        <div class="flex-1 overflow-y-auto">
          <!-- 로딩 중 -->
          <div v-if="isLoading" class="p-10 text-center text-gray-400">
            로딩 중...
          </div>

          <!-- 게시글 없음 -->
          <div v-else-if="articles.length === 0" class="p-10 text-center text-gray-400">
            게시글이 없습니다. 첫 번째 글을 작성해보세요!
          </div>

          <!-- 게시글 목록 -->
          <div v-else>
            <div 
              v-for="article in articles" 
              :key="article.id"
              @click="openArticle(article.id)"
              class="p-5 border-b border-gray-100 hover:bg-blue-50 cursor-pointer transition-colors group"
            >
              <!-- 카테고리 / 작성일 -->
              <div class="flex justify-between items-start mb-2">
                <span class="inline-block px-2 py-1 text-xs font-semibold rounded bg-gray-100 text-gray-600 mb-1">
                  {{ article.category === 'free' ? '🗣️ 자유' : '💡 정보' }}
                </span>
                <span class="text-xs text-gray-400">{{ new Date(article.created_at).toLocaleDateString() }}</span>
              </div>

              <!-- 제목 -->
              <h3 class="text-lg font-bold text-gray-800 mb-2 group-hover:text-[#3396F4] transition-colors">
                {{ article.title }}
              </h3>

              <!-- 작성자 + 조회/좋아요/댓글 -->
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

      <!-- ░ 게시글 상세 화면 ░ -->
      <div v-else-if="viewMode === 'detail' && currentArticle" class="flex-1 bg-white rounded-xl shadow-lg border border-gray-200 flex flex-col overflow-hidden max-w-4xl mx-auto w-full">
        <div class="flex-1 overflow-y-auto p-8">
          <!-- 상세 상단: 카테고리 / 날짜 / 제목 / 작성자 -->
          <div class="mb-6 border-b border-gray-100 pb-6">
            <div class="flex items-center gap-2 mb-3">
              <span class="px-2.5 py-1 text-xs font-bold rounded-full bg-blue-100 text-blue-600">
                {{ currentArticle.category === 'free' ? '자유' : '정보' }}
              </span>
              <span class="text-sm text-gray-500">{{ new Date(currentArticle.created_at).toLocaleString() }}</span>
            </div>
            <h1 class="text-2xl font-bold text-gray-900 mb-4">{{ currentArticle.title }}</h1>
            <div class="flex justify-between items-center">

              <!-- 작성자 정보 -->
              <div class="flex items-center gap-3">
                <div class="w-10 h-10 rounded-full bg-gray-200 flex items-center justify-center text-lg font-bold text-gray-500">
                  {{ currentArticle.student_name[0] }}
                </div>
                <div>
                  <p class="text-sm font-bold text-gray-800">{{ currentArticle.student_name }}</p>
                  <p class="text-xs text-gray-500">조회 {{ currentArticle.views }}</p>
                </div>
              </div>
              
              <!-- 작성자 본인일 때만 삭제 버튼 노출 -->
              <div v-if="currentArticle.is_author" class="flex gap-2">
                <button @click="deleteArticle" class="text-sm text-red-500 hover:text-red-700 font-medium px-3 py-1.5 rounded hover:bg-red-50 transition-colors">삭제</button>
              </div>
            </div>
          </div>

          <!-- 상세 이미지 (있을 경우) -->
          <div v-if="currentArticle.image" class="mb-6">
            <img :src="currentArticle.image" alt="Article Image" class="max-w-full rounded-lg shadow-sm" />
          </div>

          <!-- 상세 본문 내용 -->
          <div class="prose max-w-none mb-10 text-gray-800 whitespace-pre-wrap leading-relaxed">
            {{ currentArticle.content }}
          </div>

          <!-- 좋아요 / 스크랩 버튼 -->
          <div class="flex justify-center gap-4 mb-10">
            <!-- 좋아요 -->
            <button 
              @click="toggleLike"
              class="flex flex-col items-center justify-center w-20 h-20 rounded-full border-2 transition-all gap-1"
              :class="currentArticle.is_liked ? 'border-red-500 bg-red-50 text-red-500' : 'border-gray-200 text-gray-400 hover:border-red-300 hover:text-red-300'"
            >
              <Heart :fill="currentArticle.is_liked ? 'currentColor' : 'none'" size="28" />
              <span class="text-xs font-bold">{{ currentArticle.like_count }}</span>
            </button>

            <!-- 스크랩 -->
            <button 
              @click="toggleScrap"
              class="flex flex-col items-center justify-center w-20 h-20 rounded-full border-2 transition-all gap-1"
              :class="currentArticle.is_scrapped ? 'border-yellow-400 bg-yellow-50 text-yellow-500' : 'border-gray-200 text-gray-400 hover:border-yellow-300 hover:text-yellow-300'"
            >
              <Bookmark :fill="currentArticle.is_scrapped ? 'currentColor' : 'none'" size="28" />
              <span class="text-xs font-bold">{{ currentArticle.scrap_count }}</span>
            </button>
          </div>

          <!-- 댓글 영역 -->
          <div class="bg-gray-50 rounded-xl p-6">
            <h3 class="font-bold text-gray-800 mb-4 flex items-center gap-2">
              <MessageSquare size="18" /> 댓글 {{ currentArticle.comments.length }}
            </h3>
            
            <!-- 댓글 작성 폼 -->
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

            <!-- 댓글 목록 -->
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

                    <!-- 댓글 작성자 본인일 때만 삭제 버튼 표시 -->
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

      <!-- ░ 글쓰기 화면 ░ -->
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

          <!-- 이미지 업로드 -->
          <div class="flex items-center gap-2">
            <label class="flex items-center gap-2 cursor-pointer bg-gray-100 hover:bg-gray-200 px-4 py-2 rounded-lg transition-colors text-gray-600 font-medium text-sm">
                <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect><circle cx="8.5" cy="8.5" r="1.5"></circle><polyline points="21 15 16 10 5 21"></polyline></svg>
                이미지 추가
                <input type="file" @change="handleImageUpload" accept="image/*" class="hidden">
            </label>
             <span v-if="writeForm.image" class="text-sm text-green-600 font-medium flex items-center gap-1">
                <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>
                {{ writeForm.image.name }}
            </span>
          </div>

          <!-- 내용 -->
          <textarea 
            v-model="writeForm.content"
            placeholder="내용을 입력하세요..." 
            class="flex-1 p-4 rounded-lg border border-gray-200 focus:outline-none focus:border-[#3396F4] resize-none"
          ></textarea>

          <!-- 닉네임 옵션 + 작성 버튼 -->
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
/* 커스텀 스크롤바 스타일 (우측 스크롤) */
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
