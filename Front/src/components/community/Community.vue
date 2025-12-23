 ����<!-- // ---------------------------------------------------------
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
import { ref, onMounted, onUnmounted, watch, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '../../api'
import {
  MessageSquare, Heart, Bookmark, Eye, PenTool,
  Search,
  ChevronLeft, ChevronRight, ChevronDown, Check,
  ChevronsLeft, ChevronsRight,
  MoreVertical, ThumbsUp, Trash2, Bot
} from 'lucide-vue-next'


const route = useRoute()
const router = useRouter()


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
// - 'edit'   : 게시글 수정 화면
const viewMode = ref<'list' | 'detail' | 'write' | 'edit'>((route.query.mode as any) || 'list')

// 현재 선택된 탭: free, info, hot, best, my, scrap
const currentTab = ref((route.query.tab as string) || 'free')

// 게시글 목록 데이터
const articles = ref<any[]>([])

// 현재 상세 조회 중인 게시글 데이터
const currentArticle = ref<any>(null)

// 수정 중인 게시글 ID
const editingArticleId = ref<number | null>(null)
// 수정 시 기존 이미지 이름
const existingImageName = ref<string | null>(null)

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

// 카테고리 드롭다운 상태
const isCategoryDropdownOpen = ref(false)
const toggleCategoryDropdown = () => {
  isCategoryDropdownOpen.value = !isCategoryDropdownOpen.value
}
const selectCategory = (category: string) => {
  writeForm.value.category = category
  isCategoryDropdownOpen.value = false
}

// 댓글 작성 폼 상태
const commentContent = ref('')
const commentUseNickname = ref(false)
const isSubmittingComment = ref(false)

// 댓글 수정 상태
const editingCommentId = ref<number | null>(null)
const editCommentContent = ref('')

// 검색어 상태
const searchQuery = ref('')

// 페이지네이션 상태
const currentPage = ref(1)
const itemsPerPage = 5

// 검색 필터링된 게시글 목록
const filteredArticles = computed(() => {
  if (!searchQuery.value.trim()) return articles.value
  
  const query = searchQuery.value.toLowerCase().trim()
  return articles.value.filter(article => {
    const titleMatch = article.title?.toLowerCase().includes(query)
    const authorMatch = article.student_name?.toLowerCase().includes(query)
    const contentMatch = article.content?.toLowerCase().includes(query)
    return titleMatch || authorMatch || contentMatch
  })
})

// 페이지네이션 적용된 게시글 목록
const paginatedArticles = computed(() => {
  const start = (currentPage.value - 1) * itemsPerPage
  const end = start + itemsPerPage
  return filteredArticles.value.slice(start, end)
})

// 전체 페이지 수
const totalPages = computed(() => {
  return Math.ceil(filteredArticles.value.length / itemsPerPage) || 1
})

// 표시할 페이지 번호 목록 (최대 5개)
const visiblePages = computed(() => {
  const maxVisible = 5
  const total = totalPages.value
  const current = currentPage.value
  
  if (total <= maxVisible) {
    // 전체 페이지가 5개 이하면 모두 표시
    return Array.from({ length: total }, (_, i) => i + 1)
  }
  
  // 현재 페이지를 중심으로 5개 표시
  let start = Math.max(1, current - Math.floor(maxVisible / 2))
  let end = start + maxVisible - 1
  
  // 끝 페이지를 초과하면 조정
  if (end > total) {
    end = total
    start = Math.max(1, end - maxVisible + 1)
  }
  
  return Array.from({ length: end - start + 1 }, (_, i) => start + i)
})

// 탭이나 검색어가 바뀔 때 페이지 초기화
watch([currentTab, searchQuery], () => {
  currentPage.value = 1
})

// 커뮤니티 탭 목록 정의
// id: 내부 필터용 키
// label: UI에 표시되는 이름/이모지
const tabs = [
  { id: 'all', label: '전체게시판' },
  { id: 'free', label: '자유게시판' },
  { id: 'info', label: '정보게시판' },
  { id: 'hot', label: 'HOT 게시판' },
  { id: 'best', label: 'BEST 게시판' },
  { id: 'my', label: '내가 쓴 글' },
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
    } else if (currentTab.value === 'all') {
      // 전체보기: 파라미터 없음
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
//   - URL 파라미터를 업데이트하여 상세 화면으로 전환
const openArticle = (id: number) => {
  router.push({ query: { ...route.query, id, mode: 'detail' } })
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
    existingImageName.value = null
    // 목록 화면으로 전환 (URL 업데이트)
    router.push({ query: { tab: currentTab.value } })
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

// 댓글 페이지네이션 상태
const currentCommentPage = ref(1)
const commentsPerPage = 5

// 페이지네이션 적용된 댓글 목록
// 페이지네이션 적용된 댓글 목록 (최신순 정렬)
const paginatedComments = computed(() => {
  if (!currentArticle.value || !currentArticle.value.comments) return []
  
  // ID 기준 내림차순 정렬 (최신 댓글이 먼저 오도록)
  const sortedComments = [...currentArticle.value.comments].sort((a, b) => b.id - a.id)
  
  const start = (currentCommentPage.value - 1) * commentsPerPage
  const end = start + commentsPerPage
  return sortedComments.slice(start, end)
})

// 댓글 전체 페이지 수
const totalCommentPages = computed(() => {
  if (!currentArticle.value || !currentArticle.value.comments) return 0
  return Math.ceil(currentArticle.value.comments.length / commentsPerPage) || 1
})

// 댓글 표시할 페이지 번호 목록 (최대 5개)
const visibleCommentPages = computed(() => {
  const maxVisible = 5
  const total = totalCommentPages.value
  const current = currentCommentPage.value
  
  if (total <= maxVisible) {
    return Array.from({ length: total }, (_, i) => i + 1)
  }
  
  let start = Math.max(1, current - Math.floor(maxVisible / 2))
  let end = start + maxVisible - 1
  
  if (end > total) {
    end = total
    start = Math.max(1, end - maxVisible + 1)
  }
  
  return Array.from({ length: end - start + 1 }, (_, i) => start + i)
})

// 게시글 변경 시 댓글 페이지 초기화
watch(() => currentArticle.value?.id, () => {
  currentCommentPage.value = 1
})

// 댓글 작성 (POST /community/articles/{id}/comments/)
//   - 댓글 내용 + 닉네임 사용 여부 전송
//   - 성공 후 댓글 입력 초기화 + 게시글 상세 재로딩
const submitComment = async () => {
  if (!commentContent.value.trim() || !currentArticle.value || isSubmittingComment.value) return
  
  isSubmittingComment.value = true
  try {
    await api.post(`/community/articles/${currentArticle.value.id}/comments/`, {
      content: commentContent.value,
      use_nickname: commentUseNickname.value
    })

    // 댓글 입력 폼 초기화
    commentContent.value = ''
    commentUseNickname.value = false
    // 최신 댓글 상태를 보기 위해 상세 정보 다시 불러오기
    const response = await api.get(`/community/articles/${currentArticle.value.id}/`)
    currentArticle.value = response.data
  } catch (error) {
    console.error('Comment error:', error)
  } finally {
    isSubmittingComment.value = false
  }
}

// 댓글 삭제 (DELETE /community/comments/{id}/)
//   - 본인이 작성한 댓글만 삭제 버튼 노출 (템플릿에서 is_author로 제어)
//   - 삭제 후 현 게시글 상세 정보 재로딩
const deleteComment = async (commentId: number) => {
  if (!confirm('댓글을 삭제하시겠습니까?')) return
  try {
    await api.delete(`/community/comments/${commentId}/`)
    // 삭제 후 최신 게시글 정보를 다시 불러와서 UI 업데이트
    if (currentArticle.value) {
      const response = await api.get(`/community/articles/${currentArticle.value.id}/`)
      currentArticle.value = response.data
    }
  } catch (error) {
    console.error('Failed to delete comment:', error)
  }
}

// 댓글 수정 모드 진입
const openCommentEdit = (comment: any) => {
  editingCommentId.value = comment.id
  editCommentContent.value = comment.content
}

// 댓글 수정 취소
const cancelCommentEdit = () => {
  editingCommentId.value = null
  editCommentContent.value = ''
}

// 댓글 수정 제출
const updateComment = async (commentId: number) => {
  if (!editCommentContent.value.trim()) return

  try {
    await api.put(`/community/comments/${commentId}/`, {
      content: editCommentContent.value
    })

    // 수정 후 초기화
    editingCommentId.value = null
    editCommentContent.value = ''

    // 최신 정보 로드
    if (currentArticle.value) {
      const response = await api.get(`/community/articles/${currentArticle.value.id}/`)
      currentArticle.value = response.data
    }
  } catch (error) {
    console.error('Failed to update comment:', error)
    alert('댓글 수정 실패')
  }
}

// 게시글 삭제 (DELETE /community/articles/{id}/)
//   - 작성자 본인일 때만 삭제 버튼 노출
//   - 삭제 후 목록 화면으로 전환 및 리스트 재로딩
const deleteArticle = async () => {
  if (!confirm('정말 삭제하시겠습니까?')) return
  try {
    await api.delete(`/community/articles/${currentArticle.value.id}/`)
    router.push({ query: { tab: currentTab.value } })
  } catch (error) {
    console.error('Delete article error:', error)
  }
}

// 게시글 수정 모드로 전환
const openEditMode = () => {
  if (!currentArticle.value) return
  
  // 현재 게시글 데이터로 폼 채우기
  writeForm.value = {
    title: currentArticle.value.title,
    content: currentArticle.value.content,
    category: currentArticle.value.category,
    use_nickname: currentArticle.value.use_nickname,
    image: null // 기존 이미지는 유지, 새 이미지 업로드 시에만 변경
  }

  // 기존 이미지 URL에서 파일명 추출
  if (currentArticle.value.image) {
    const urlParts = currentArticle.value.image.split('/')
    existingImageName.value = decodeURIComponent(urlParts[urlParts.length - 1])
  } else {
    existingImageName.value = null
  }
  
  editingArticleId.value = currentArticle.value.id
  router.push({ query: { ...route.query, mode: 'edit', id: currentArticle.value.id } })
}

// 게시글 수정 (PUT /community/articles/{id}/)
const updateArticle = async () => {
  if (!writeForm.value.title || !writeForm.value.content) {
    alert('제목과 내용을 입력해주세요.')
    return
  }

  if (!editingArticleId.value) return

  try {
    const formData = new FormData()
    formData.append('title', writeForm.value.title)
    formData.append('content', writeForm.value.content)
    formData.append('category', writeForm.value.category)
    formData.append('use_nickname', writeForm.value.use_nickname.toString())
    
    if (writeForm.value.image) {
      formData.append('image', writeForm.value.image)
    }

    await api.put(`/community/articles/${editingArticleId.value}/`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })

    alert('게시글이 수정되었습니다.')

    const articleId = editingArticleId.value
    // 폼 초기화
    writeForm.value = { title: '', content: '', category: 'free', use_nickname: false, image: null }
    editingArticleId.value = null
    existingImageName.value = null
    currentArticle.value = null // Force reload in watcher
    // 상세 화면으로 전환
    router.push({ query: { tab: currentTab.value, mode: 'detail', id: articleId } })
  } catch (error) {
    console.error('Failed to update article:', error)
    alert('게시글 수정 실패')
  }
}

// 라우트 쿼리 변경 감지 (뒤로가기/앞으로가기 포함)
watch(() => route.query, async (newQuery) => {
  const mode = (newQuery.mode as any) || 'list'
  const tab = (newQuery.tab as string) || 'free'
  const id = newQuery.id ? Number(newQuery.id) : null

  viewMode.value = mode
  currentTab.value = tab

  if (mode === 'write') {
    // 현재 보고 있는 탭이 '자유' 또는 '정보'라면 해당 카테고리를 기본값으로 설정
    const initialCategory = (tab === 'free' || tab === 'info') ? tab : 'free'
    writeForm.value = { 
      title: '', 
      content: '', 
      category: initialCategory, 
      use_nickname: false, 
      image: null 
    }
    existingImageName.value = null
  } else if (mode === 'detail' && id) {
    // 상세 정보 로드 (이미 로드된 글이 아니거나 ID가 바뀐 경우)
    if (!currentArticle.value || currentArticle.value.id !== id) {
      try {
        const response = await api.get(`/community/articles/${id}/`)
        currentArticle.value = response.data
      } catch (error) {
        console.error('Failed to load article:', error)
        router.push({ query: { tab } })
      }
    }
  } else if (mode === 'list') {
    fetchArticles()
  }
}, { immediate: true })

onMounted(() => {
  // 클릭 시 드롭다운 닫기 이벤트 등록
  window.addEventListener('click', closeDropdowns)
})

onUnmounted(() => {
  window.removeEventListener('click', closeDropdowns)
})

const closeDropdowns = () => {
  isCategoryDropdownOpen.value = false
}
</script>

<template>
  <div class="page-wrapper">
    <div class="content-container">
      
      <!-- Header Section -->
      <div class="header-section">
        <h2 class="text-2xl font-bold text-gray-800">커뮤니티</h2>
        <p class="text-sm text-gray-400 mt-1">SSAFY Student Community Hub</p>
      </div>

      <!-- Main Content (Assistant Bubble) -->
      <div class="message-item assistant scaled-content">
        <div class="profile-icon">
          <Bot size="20" class="text-white" />
        </div>
        <div class="message-bubble assistant highlight-bubble w-full flex flex-col">
          <div class="flex items-center justify-between mb-6">
            <span class="text-sm font-bold text-blue-400 uppercase tracking-wider">
              {{ viewMode === 'list' ? currentTab.toUpperCase() + ' BOARD' : (viewMode === 'edit' ? 'EDIT ARTICLE' : viewMode.toUpperCase()) }}
            </span>
            
            
            <div class="flex gap-2">
              <!-- 목록 화면일 때: '글쓰기' 버튼 -->
              <button 
                v-if="viewMode === 'list'"
                @click="router.push({ query: { ...route.query, mode: 'write' } })"
                class="community-header-btn">
                <PenTool size="14" />
                글쓰기
              </button>

              <!-- 상세/글쓰기 화면일 때: '목록으로' 버튼 -->
              <button 
                v-else
                @click="router.push({ query: { tab: currentTab } })"
                class="community-header-btn">
                <ChevronLeft size="14" />
                목록으로
              </button>
            </div>
          </div>

          <!-- ░ Layout: Left Tabs + Right Content ░ -->
          <div class="community-layout">
            
            <!-- Left: Tabs (Always visible in list mode, hidden in others for focus) -->
            <div v-if="viewMode === 'list'" class="sidebar-area">
              <button
                v-for="tab in tabs"
                :key="tab.id"
                @click="router.push({ query: { tab: tab.id } })"
                class="w-full text-center px-4 py-3 rounded-xl text-sm font-bold transition-all group"
                :class="currentTab === tab.id ? 'bg-white text-blue-600 shadow-md border border-blue-100' : 'text-gray-400 hover:bg-white/50 hover:text-gray-600'"
              >
                {{ tab.label }}
              </button>
            </div>

            <!-- Right: Content Area -->
            <div class="flex-1 bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden flex flex-col">
              
              <!-- padding 전용 inner wrapper (여백 제어는 여기서만) -->
              <div class="flex-1 flex flex-col px-6 py-4">

                <!-- ░ Article List ░ -->
                <div v-if="viewMode === 'list'" class="flex-1 flex flex-col">
                  <!-- List Header -->
                    <div class="p-4 border-b border-gray-50 flex justify-between items-center bg-gray-50/30">
                      <span class="text-[10px] font-bold text-gray-400 uppercase tracking-wider">TOTAL {{ filteredArticles.length }} ARTICLES</span>
                      <div class="relative group">
                        <Search class="absolute left-4 top-1/2 -translate-y-1/2 text-gray-300 group-focus-within:text-blue-400 transition-colors" size="16" />
                        <input v-model="searchQuery" type="text" placeholder="검색..." class="pl-11 pr-4 py-2 bg-white border border-gray-100 rounded-full text-sm focus:outline-none focus:border-blue-300 focus:ring-4 focus:ring-blue-500/5 transition w-48">
                      </div>
                    </div>

                  <!-- List Body -->
                  <div class="flex-1 flex flex-col overflow-hidden">
                    <div v-if="isLoading" class="flex-1 flex flex-col items-center justify-center p-20 text-center">
                      <div class="inline-block animate-spin rounded-full h-6 w-6 border-2 border-blue-500 border-t-transparent"></div>
                      <p class="text-xs text-gray-400 mt-2 font-bold">불러오는 중...</p>
                    </div>
                    <div v-else-if="filteredArticles.length === 0" class="flex-1 flex flex-col items-center justify-center p-20 text-center">
                      <div class="flex flex-col items-center justify-center">
                        <MessageSquare size="48" class="text-gray-100 mb-4" />
                        <p class="text-base text-gray-400 font-bold">검색 결과가 없습니다.</p>
                      </div>
                    </div>
                    <div v-else class="flex-1 overflow-y-auto custom-scrollbar divide-y divide-gray-50 px-6">
                      <div 
                        v-for="article in paginatedArticles" 
                        :key="article.id"
                        @click="openArticle(article.id)"
                        class="py-6 hover:bg-blue-50/30 cursor-pointer transition-all group relative"
                      >
                        <!-- Header: Category and Date -->
                        <div class="flex justify-between items-start mb-2">
                          <span class="px-2 py-0.5 rounded-lg text-[9px] font-bold bg-blue-50 text-blue-500">
                            {{ article.category === 'free' ? '자유게시판' : '정보게시판' }}
                          </span>
                          <span class="text-[10px] font-medium text-gray-400">{{ new Date(article.created_at).toLocaleDateString() }}</span>
                        </div>

                        <!-- Main Content Area: Text + Thumbnail -->
                        <div class="flex gap-4 mb-2">
                          <!-- Left: Title and Content Preview -->
                          <div class="flex-1 min-w-0 ml-6">
                            <h3 class="text-base font-extrabold text-gray-900 mb-1 group-hover:text-blue-600 transition-colors line-clamp-1 leading-tight">
                              {{ article.title }}
                            </h3>
                            <p class="text-sm text-gray-500 line-clamp-1 mb-2">
                              {{ article.content ? article.content.substring(0, 20) + (article.content.length > 20 ? '...' : '') : '' }}
                            </p>
                          </div>

                          <!-- Right: Thumbnail Image (if exists) -->
                          <div v-if="article.image" class="flex-shrink-0">
                            <img 
                              :src="article.image" 
                              alt="thumbnail"
                              class="w-14 h-14 rounded-lg object-cover"
                            />
                          </div>
                        </div>

                        <!-- Footer: Author and Stats -->
                        <div class="flex items-center gap-4 text-[10px] font-medium text-gray-400">
                          <span class="text-gray-500 font-semibold text-[9px]">{{ article.student_name }}</span>
                          <div class="flex items-center gap-3">
                            <span class="flex items-center gap-1"><Eye size="12"/> {{ article.views }}</span>
                            <span class="flex items-center gap-1 text-red-400/70"><Heart size="12"/> {{ article.like_count }}</span>
                            <span class="flex items-center gap-1 text-blue-400/70"><MessageSquare size="12"/> {{ article.comment_count }}</span>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>

                  <!-- Pagination Controls - Outside scroll area -->
                  <div v-if="totalPages > 1" class="p-6 border-t border-gray-200 bg-white flex justify-center items-center gap-2">
                    <!-- First Page Button -->
                    <button 
                      @click="currentPage = 1" 
                      :disabled="currentPage === 1"
                      class="pagination-nav-btn"
                      :class="currentPage === 1 ? 'disabled' : ''"
                    >
                      <ChevronsLeft size="16" />
                    </button>

                    <!-- Previous Page Button -->
                    <button 
                      @click="currentPage--" 
                      :disabled="currentPage === 1"
                      class="pagination-nav-btn"
                      :class="currentPage === 1 ? 'disabled' : ''"
                    >
                      <ChevronLeft size="16" />
                    </button>

                    <!-- Page Number Buttons -->
                    <div class="flex items-center gap-2">
                      <button 
                        v-for="page in visiblePages" 
                        :key="page"
                        @click="currentPage = page"
                        class="pagination-page-btn"
                        :class="currentPage === page ? 'active' : ''"
                      >
                        {{ page }}
                      </button>
                    </div>

                    <!-- Next Page Button -->
                    <button 
                      @click="currentPage++" 
                      :disabled="currentPage === totalPages"
                      class="pagination-nav-btn"
                      :class="currentPage === totalPages ? 'disabled' : ''"
                    >
                      <ChevronRight size="16" />
                    </button>

                    <!-- Last Page Button -->
                    <button 
                      @click="currentPage = totalPages" 
                      :disabled="currentPage === totalPages"
                      class="pagination-nav-btn"
                      :class="currentPage === totalPages ? 'disabled' : ''"
                    >
                      <ChevronsRight size="16" />
                    </button>
                  </div>
                </div>

                <!-- ░ Article Detail ░ -->
                <div v-else-if="viewMode === 'detail' && currentArticle" class="flex-1 flex flex-col overflow-y-auto custom-scrollbar">
                  <div class="w-full max-w-3xl mx-auto px-6 py-8 space-y-8">
                    <!-- Header Section -->
                    <div class="border-t border-gray-100 border-b border-gray-100 py-8">
                      <div class="flex items-center gap-3 mb-4">
                        <span class="px-3 py-1 text-[10px] font-bold rounded-lg bg-blue-50 text-blue-500 uppercase tracking-wider">
                          {{ currentArticle.category === 'free' ? '자유게시판' : '정보게시판' }}
                        </span>
                        <span class="text-[10px] font-bold text-gray-300">{{ new Date(currentArticle.created_at).toLocaleString() }}</span>
                      </div>
                      
                      <h1 class="text-2xl md:text-3xl font-black text-slate-900 mb-6 leading-[1.3] tracking-tight">
                        {{ currentArticle.title }}
                      </h1>

                      <div class="flex justify-between items-center">
                        <div class="flex items-center gap-3">
                          <p class="text-sm font-bold text-gray-800">글쓴이 : {{ currentArticle.student_name }}</p>
                          <span class="text-[10px] font-bold text-gray-400 uppercase tracking-widest">VIEWS {{ currentArticle.views }}</span>
                        </div>
                        <div v-if="currentArticle.is_author" class="flex items-center gap-2">
                          <button @click="openEditMode" 
                            class="p-2.5 text-gray-300 hover:text-blue-500 hover:bg-blue-50 rounded-2xl transition-all active:scale-90">
                            <PenTool size="20" />
                          </button>
                          <button @click="deleteArticle" 
                            class="p-2.5 text-gray-300 hover:text-red-500 hover:bg-red-50 rounded-2xl transition-all active:scale-90">
                            <Trash2 size="20" />
                          </button>
                        </div>
                      </div>
                    </div>

                    <!-- Content Section -->
                    <div class="py-8">
                      <div v-if="currentArticle.image" class="max-w-2xl mx-auto rounded-3xl overflow-hidden shadow-md border border-gray-100">
                        <img :src="currentArticle.image" alt="Article Image" class="w-full h-auto object-cover" />
                      </div>

                      <!-- Explicit Layout Spacer: Guarantees 40px layout gap -->
                      <div v-if="currentArticle.image" style="height: 30px; min-height: 30px; width: 100%; flex-shrink: 0;"></div>

                      <div class="text-[15px] text-gray-600 whitespace-pre-wrap leading-[1.8] tracking-normal px-4 md:px-8 pb-10">
                        {{ currentArticle.content }}
                      </div>
                    </div>

                    <!-- Actions (Like/Scrap): 명확한 독립 영역 확보 -->
                    <div class="flex justify-center items-center py-16">
                      <!-- Like Button Area -->
                      <div class="w-36 flex justify-center">
                        <button @click="toggleLike" 
                          class="flex items-center gap-3 px-6 py-3 transition-all active:scale-90 group"
                          :class="currentArticle.is_liked ? 'text-red-500' : 'text-gray-400 hover:text-red-400'">
                          <Heart :fill="currentArticle.is_liked ? 'currentColor' : 'none'" size="26" class="transition-all" />
                          <span class="text-sm font-black">{{ currentArticle.like_count }}</span>
                        </button>
                      </div>

                      <!-- Visual Anchor (Stronger Separator) -->
                      <div class="w-px h-8 bg-gray-100 mx-4"></div>

                      <!-- Scrap Button Area -->
                      <div class="w-36 flex justify-center">
                        <button @click="toggleScrap" 
                          class="flex items-center gap-3 px-6 py-3 transition-all active:scale-90 group"
                          :class="currentArticle.is_scrapped ? 'text-orange-400' : 'text-gray-400 hover:text-orange-300'">
                          <Bookmark :fill="currentArticle.is_scrapped ? 'currentColor' : 'none'" size="26" class="transition-all" />
                          <span class="text-sm font-black">{{ currentArticle.scrap_count }}</span>
                        </button>
                      </div>
                    </div>

                    <!-- Comments Section -->
                    <!-- COMMENTS 섹션 상단 구분선 -->
                    <div class="border-t border-gray-100 mb-8"></div>
                    
                    <div class="space-y-12">
                        <h3 class="text-sm font-bold text-gray-400 uppercase tracking-[0.2em] flex items-center gap-2 mb-4">
                          <MessageSquare size="16" /> COMMENTS ({{ currentArticle.comments.length }})
                        </h3>
                        
                        <div class="mb-8 space-y-4">
                          <div class="flex gap-3">
                            <input v-model="commentContent" @keyup.enter="submitComment" type="text" placeholder="댓글을 남겨주세요" 
                              class="flex-1 px-6 py-4 bg-white border border-gray-200 rounded-2xl text-sm focus:outline-none focus:border-blue-500 focus:ring-4 focus:ring-blue-500/5 transition shadow-sm">
                            <button @click="submitComment" :disabled="isSubmittingComment"
                              class="w-32 py-4 btn-primary rounded-2xl text-sm font-bold shadow-lg shadow-blue-500/20 transition-all active:scale-95"
                              :class="{ 'opacity-50 cursor-not-allowed': isSubmittingComment }">
                              {{ isSubmittingComment ? '등록 중...' : '등록' }}
                            </button>
                          </div>
                          <label class="flex items-center gap-2 cursor-pointer ml-1 group w-fit">
                            <input type="checkbox" v-model="commentUseNickname" class="scale-90 rounded accent-gray-400 focus:ring-0 transition-all" />
                            <span class="text-[10px] font-bold text-gray-400 group-hover:text-gray-600 transition-colors">닉네임으로 작성</span>
                          </label>
                        </div>

                        <!-- 댓글 목록 상단 구분선 -->
                        <div class="border-t border-gray-100 mb-8"></div>

                        <div class="space-y-4">
                          <div v-for="comment in paginatedComments" :key="comment.id" 
                            class="bg-white px-6 py-4 rounded-2xl border border-gray-100/50 shadow-sm group hover:shadow-md transition-all">
                            <div class="flex justify-between items-start mb-2">
                              <span class="text-sm font-bold text-gray-800">{{ comment.student_name }}</span>
                              <div class="flex items-center gap-3">
                                <span class="text-[10px] font-bold text-gray-300">{{ new Date(comment.created_at).toLocaleString() }}</span>
                                <div v-if="comment.is_author" class="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-all">
                                  <button @click="openCommentEdit(comment)"
                                    class="p-1.5 text-gray-200 hover:text-blue-400">
                                    <PenTool size="14" />
                                  </button>
                                  <button @click="deleteComment(comment.id)"
                                    class="p-1.5 text-gray-200 hover:text-red-400">
                                    <Trash2 size="14" />
                                  </button>
                                </div>
                              </div>
                            </div>

                            <!-- Edit Mode -->
                            <div v-if="editingCommentId === comment.id" class="space-y-3">
                              <textarea v-model="editCommentContent" rows="3"
                                class="w-full px-4 py-3 bg-gray-50 border border-gray-100 rounded-2xl text-sm focus:outline-none focus:border-blue-500 transition shadow-sm resize-none"></textarea>
                              <div class="flex justify-end gap-2.5">
                                <button @click="cancelCommentEdit" 
                                  class="px-6 py-2.5 bg-gray-100 text-gray-500 rounded-xl text-[12px] font-bold hover:bg-gray-200 transition-all active:scale-95">
                                  취소
                                </button>
                                <button @click="updateComment(comment.id)" 
                                  class="px-6 py-2.5 btn-primary rounded-xl text-[12px] font-bold shadow-lg shadow-blue-500/20 transition-all active:scale-95">
                                  수정
                                </button>
                              </div>
                            </div>
                            <!-- Display Mode -->
                            <p v-else class="text-[13px] text-gray-600 leading-relaxed">{{ comment.content }}</p>
                          </div>
                        </div>


                        <!-- Pagination Container with Forced Spacing -->
                        <div v-if="totalCommentPages > 1" style="margin-top: 40px; width: 100%;">
                          <div class="flex justify-center items-center gap-2">
                           <!-- First Page Button -->
                           <button 
                             @click="currentCommentPage = 1" 
                             :disabled="currentCommentPage === 1"
                             class="pagination-nav-btn"
                             :class="currentCommentPage === 1 ? 'disabled' : ''"
                           >
                             <ChevronsLeft size="16" />
                           </button>

                           <!-- Previous Page Button -->
                           <button 
                             @click="currentCommentPage--" 
                             :disabled="currentCommentPage === 1"
                             class="pagination-nav-btn"
                             :class="currentCommentPage === 1 ? 'disabled' : ''"
                           >
                             <ChevronLeft size="16" />
                           </button>

                           <!-- Page Number Buttons -->
                           <div class="flex items-center gap-2">
                             <button 
                               v-for="page in visibleCommentPages" 
                               :key="page"
                               @click="currentCommentPage = page"
                               class="pagination-page-btn"
                               :class="currentCommentPage === page ? 'active' : ''"
                             >
                               {{ page }}
                             </button>
                           </div>

                           <!-- Next Page Button -->
                           <button 
                             @click="currentCommentPage++" 
                             :disabled="currentCommentPage === totalCommentPages"
                             class="pagination-nav-btn"
                             :class="currentCommentPage === totalCommentPages ? 'disabled' : ''"
                           >
                             <ChevronRight size="16" />
                           </button>

                           <!-- Last Page Button -->
                           <button 
                             @click="currentCommentPage = totalCommentPages" 
                             :disabled="currentCommentPage === totalCommentPages"
                             class="pagination-nav-btn"
                             :class="currentCommentPage === totalCommentPages ? 'disabled' : ''"
                           >
                             <ChevronsRight size="16" />
                           </button>
                         </div>
                        </div>
                      </div>
                    </div>
                  </div>

                <!-- ░ Write/Edit Form ░ -->
                <div v-else-if="viewMode === 'write' || viewMode === 'edit'" class="flex-1 flex flex-col p-8">
                  <div class="mb-6">
                    <label class="text-xs font-bold text-gray-400 ml-1 mb-6 uppercase tracking-wider block">TITLE & CATEGORY</label>
                    <div class="flex gap-3 mb-16">
                      <div class="relative min-w-[240px]">
                        <button 
                          @click.stop="toggleCategoryDropdown"
                          type="button"
                          class="w-full flex items-center gap-4 px-6 py-3 bg-gray-50 border border-gray-100 rounded-xl text-sm font-bold text-gray-600 hover:bg-white hover:border-blue-500 transition-all shadow-sm"
                        >
                          <span class="flex-1 text-left">{{ writeForm.category === 'free' ? '자유게시판' : '정보게시판' }}</span>
                          <ChevronDown size="16" :class="{ 'rotate-180': isCategoryDropdownOpen }" class="text-gray-400 transition-transform duration-300 flex-shrink-0" />
                        </button>
                        
                        <!-- Dropdown Menu -->
                        <div v-if="isCategoryDropdownOpen" 
                          class="absolute top-full left-0 w-full mt-2 bg-white border border-gray-100 rounded-xl shadow-xl z-30 overflow-hidden py-1.5 animate-fade-in-up"
                        >
                          <div 
                            @click="selectCategory('free')"
                            class="flex items-center gap-4 px-6 py-3 text-sm font-bold cursor-pointer transition-colors"
                            :class="writeForm.category === 'free' ? 'text-blue-600 bg-blue-50/50' : 'text-gray-500 hover:bg-gray-50'"
                          >
                            <span class="flex-1 text-left">자유게시판</span>
                            <Check v-if="writeForm.category === 'free'" size="16" class="flex-shrink-0" />
                          </div>
                          <div 
                            @click="selectCategory('info')"
                            class="flex items-center gap-4 px-6 py-3 text-sm font-bold cursor-pointer transition-colors"
                            :class="writeForm.category === 'info' ? 'text-blue-600 bg-blue-50/50' : 'text-gray-500 hover:bg-gray-50'"
                          >
                            <span class="flex-1 text-left">정보게시판</span>
                            <Check v-if="writeForm.category === 'info'" size="16" class="flex-shrink-0" />
                          </div>
                        </div>
                      </div>
                      <input v-model="writeForm.title" type="text" placeholder="제목을 입력하세요" 
                        class="flex-1 px-6 py-3 bg-white border border-gray-200 rounded-xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm">
                    </div>
                  </div>

                  <div class="mb-12">
                    <label class="block text-xs font-bold text-gray-400 ml-1 mb-4 uppercase tracking-wider">CONTENT</label>
                    <textarea v-model="writeForm.content" placeholder="내용을 입력하세요..." rows="12"
                      class="w-full px-6 py-4 bg-white border border-gray-200 rounded-2xl text-sm focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/10 transition shadow-sm resize-none leading-relaxed"></textarea>
                  </div>

                  <div class="flex items-center justify-between pt-4 mt-8">
                    <div class="flex items-center gap-6">
                      <label class="flex items-center gap-2 cursor-pointer group">
                        <div class="p-2 bg-gray-50 rounded-xl group-hover:bg-blue-50 transition-colors text-gray-400 group-hover:text-blue-500">
                          <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect><circle cx="8.5" cy="8.5" r="1.5"></circle><polyline points="21 15 16 10 5 21"></polyline></svg>
                        </div>
                        <span class="text-sm font-bold text-gray-500 group-hover:text-gray-700">이미지 추가</span>
                        <input type="file" @change="handleImageUpload" accept="image/*" class="hidden">
                      </label>
                      <span v-if="writeForm.image" class="text-[10px] font-bold text-blue-500 bg-blue-50 px-2 py-1 rounded-lg">
                        {{ writeForm.image.name }}
                      </span>
                      <span v-else-if="viewMode === 'edit' && existingImageName" class="text-[10px] font-bold text-blue-500 bg-blue-50 px-2 py-1 rounded-lg">
                        {{ existingImageName }}
                      </span>
                      
                      <label class="flex items-center gap-2 cursor-pointer group">
                        <input type="checkbox" v-model="writeForm.use_nickname" class="scale-90 rounded accent-gray-500 focus:ring-0 transition-all" />
                        <span class="text-sm font-bold text-gray-500 group-hover:text-gray-700">닉네임으로 작성</span>
                      </label>
                    </div>

                    <button @click="viewMode === 'edit' ? updateArticle() : submitArticle()" class="w-32 py-3 btn-primary rounded-xl text-sm font-bold shadow-lg shadow-blue-600/20 active:scale-95 transition-all">
                      {{ viewMode === 'edit' ? '수정 완료' : '작성 완료' }}
                    </button>
                  </div>
                </div>

          </div>
        </div>
      </div>
    </div>
  </div>
</div>
</div>
</template>

<style scoped>
/* Page Layout */
.page-wrapper {
  width: 100%;
  min-height: 100%;
  background-color: white;
  display: flex;
  justify-content: center;
  padding-top: 2rem;
  padding-bottom: 4rem;
}

.content-container {
  width: 100%;
  max-width: 1200px;
  padding: 0 2rem;
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.header-section {
  text-align: center;
  margin-bottom: 1rem;
}

/* Community Layout */
.community-layout {
  display: flex;
  gap: 40px; /* 사이드바와 본문 사이의 적절한 간격 */
  min-height: 550px;
  flex: 1;
  width: 100%;
}

.sidebar-area {
  width: 150px; /* 가로 길이만 대폭 축소 */
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

/* Chat Bubbles */
.message-item {
  display: flex;
  width: 100%;
  gap: 12px;
}

.message-item.assistant {
  justify-content: flex-start;
}

.scaled-content {
  transform: scale(0.9);
  transform-origin: top center;
}

.profile-icon {
    width: 36px;
    height: 36px;
    background-color: #3B82F6;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    margin-top: 4px;
}

.message-bubble {
  padding: 40px;
  border-radius: 24px;
  border-bottom-left-radius: 4px;
  font-size: 15px;
  line-height: 1.6;
  box-shadow: 0 4px 10px -2px rgba(0, 0, 0, 0.05);
  background-color: #F3F4F6;
  color: #1F2937;
  border: 1px solid #E5E7EB;
}

.highlight-bubble {
  background-color: #EFF6FF;
  border-color: #DBEAFE;
}

/* Custom Scrollbar */
.custom-scrollbar::-webkit-scrollbar {
  width: 5px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: #E2E8F0;
  border-radius: 10px;
}
.custom-scrollbar::-webkit-scrollbar-thumb:hover {
  background: #CBD5E0;
}

/* Line Clamp */
.line-clamp-1 {
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

/* Animation */
@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

.animate-fade-in-up {
    animation: fadeInUp 0.2s ease-out forwards;
}

/* Pagination Button Styles */
.pagination-nav-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 40px;
    height: 40px;
    padding: 8px;
    background-color: #eff6ff;
    color: #3b82f6;
    border-radius: 9999px;
    font-size: 14px;
    font-weight: 700;
    transition: all 0.3s ease;
    cursor: pointer;
    border: none;
}

.pagination-nav-btn:hover:not(.disabled) {
    background-color: #dbeafe;
    transform: scale(1.05);
}

.pagination-nav-btn.disabled {
    background-color: #eff6ff;
    color: #3b82f6;
    cursor: not-allowed;
    pointer-events: none;
}

.pagination-page-btn {
    display: flex;
    align-items: center;
    justify-content: center;
    min-width: 40px;
    height: 40px;
    padding: 8px 12px;
    background-color: #eff6ff;
    color: #3b82f6;
    border-radius: 9999px;
    font-size: 14px;
    font-weight: 700;
    transition: all 0.3s ease;
    cursor: pointer;
    border: none;
}

.pagination-page-btn:hover:not(.active) {
    background-color: #dbeafe;
    transform: scale(1.05);
}

.pagination-page-btn.active {
    background-color: #3b82f6;
    color: white;
    box-shadow: 0 4px 6px -1px rgba(59, 130, 246, 0.3);
    transform: scale(1.1);
}

/* Community Header Action Buttons Style (Matched with Evaluation Page) */
.community-header-btn {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 8px 18px;
    background-color: #ffffff;
    color: #3b82f6;
    border-radius: 9999px;
    font-size: 15px;
    font-weight: 700;
    transition: all 0.3s ease;
    cursor: pointer;
    border: 1px solid #dbeafe;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
    white-space: nowrap;
}

.community-header-btn:hover {
    font-size: 16px;
    font-weight: 800;
    background-color: #eff6ff;
    color: #2563eb;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}
</style>



