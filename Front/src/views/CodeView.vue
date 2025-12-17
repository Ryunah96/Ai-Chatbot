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
  <div class="min-h-screen bg-gray-100 flex flex-col">
    <!-- Header -->
    <header class="bg-white sticky top-0 z-40 border-b border-gray-200">
      <div class="h-16 flex items-center justify-between px-4 sm:px-6 lg:px-8">

        <!-- 🔹 왼쪽 뒤로가기 버튼 -->
        <button
          @click="goBack"
          class="flex items-center gap-1 px-3 py-1.5
                bg-gray-200 text-gray-700 rounded-lg
                hover:bg-gray-300 transition text-sm"
        >
          <ArrowLeft size="16" />
          뒤로가기
        </button>

        <!-- 🔹 가운데 제목 -->
        <h1 class="text-lg font-semibold flex items-center gap-2 text-gray-800">
          <Code2 size="20" class="text-[#3396F4]" />
          {{ problemTitleForViewing }}
        </h1>

        <!-- 🔹 오른쪽 복사하기 버튼 -->
        <button
          @click="copyCode"
          class="flex items-center justify-center gap-1 px-3 py-1.5
                bg-[#3396F4] text-white rounded-lg
                hover:bg-[#2a7bd4] transition text-sm relative"
          style="width: 120px;"
        >
          <Clipboard size="16" />
          {{ copied ? '복사됨!' : '복사하기' }}
        </button>

      </div>
    </header>



    <!-- Code Content -->
    <main class="flex-1 overflow-auto bg-gray-100 relative z-0">

      <div class="max-w-6xl mx-auto px-4 py-6">
        <div class="bg-[#1e1e1e] rounded-xl shadow-lg overflow-hidden">
          <pre
            ref="codeBlockRef"
            class="text-gray-300 font-mono text-sm p-6 leading-relaxed whitespace-pre"
          ><code>{{ codeForViewing }}</code></pre>
        </div>
      </div>
    </main>

  </div>
</template>

