<script setup>
import { ref, onMounted } from 'vue' // Import ref for copied state
import { useRouter } from 'vue-router'
import { useAuth } from '../stores/auth'
import { Code2, ArrowLeft, Clipboard } from 'lucide-vue-next' // Import Clipboard icon

const router = useRouter()
const { codeForViewing, problemTitleForViewing, clearCodeForViewing } = useAuth()

const codeBlockRef = ref(null) // Ref for the code block
const copied = ref(false) // State for "Copied!" feedback

onMounted(() => {
  console.log('CodeView.vue mounted, codeForViewing:', codeForViewing.value);
  console.log('problemTitleForViewing:', problemTitleForViewing.value);
});

const goBack = () => {
  clearCodeForViewing()
  router.push({ path: '/', query: { page: 'algorithm' } })
}

const copyCode = async () => {
  if (codeBlockRef.value && codeForViewing.value) {
    try {
      await navigator.clipboard.writeText(codeForViewing.value)
      copied.value = true
      setTimeout(() => {
        copied.value = false
      }, 2000) // Show "Copied!" for 2 seconds
    } catch (err) {
      console.error('Failed to copy code:', err)
      alert('코드 복사에 실패했습니다.')
    }
  }
}
</script>

<template>
  <div class="min-h-screen bg-[var(--bg-page)] flex flex-col">
    <!-- Header -->
    <!-- Header -->
    <header class="bg-white border-b border-[var(--border-light)] shadow-sm">
      <div class="h-16 max-w-7xl mx-auto flex items-center justify-between px-6">

        <!-- 🔹 왼쪽 뒤로가기 버튼 -->
        <button
          @click="goBack"
          class="flex items-center gap-1 px-4 py-2
                bg-[#F0F4F9] text-[var(--text-body)] rounded-lg
                hover:bg-gray-200 transition text-sm font-medium"
        >
          <ArrowLeft size="16" />
          뒤로가기
        </button>

        <!-- 🔹 가운데 제목 -->
        <h1 class="saas-title text-xl flex items-center gap-2">
          <Code2 size="22" class="text-[var(--primary-blue)]" />
          {{ problemTitleForViewing }}
        </h1>

        <!-- 🔹 오른쪽 복사하기 버튼 -->
        <button
          @click="copyCode"
          class="flex items-center justify-center gap-1 px-4 py-2
                btn-primary rounded-lg
                transition text-sm font-bold relative"
          style="min-width: 100px;"
        >
          <Clipboard size="16" />
          {{ copied ? '복사됨!' : '복사하기' }}
        </button>

      </div>
    </header>



    <!-- Code Content -->
    <main class="flex-1 overflow-auto relative z-0">

      <div class="max-w-6xl mx-auto px-6 py-10">
        <div class="saas-card !p-0 !bg-[#1e1e1e] border-none shadow-2xl overflow-hidden animate-in fade-in slide-in-from-bottom-2">
          <pre
            ref="codeBlockRef"
            class="text-gray-300 font-mono text-sm p-6 leading-relaxed whitespace-pre"
          ><code>{{ codeForViewing }}</code></pre>
        </div>
      </div>
    </main>

  </div>
</template>

