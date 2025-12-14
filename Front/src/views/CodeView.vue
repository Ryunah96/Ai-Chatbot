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
    <header class="bg-white shadow-sm sticky top-0 z-10">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-3 flex items-center gap-4">
        <h1 class="text-xl font-semibold flex items-center gap-2 text-gray-800 flex-shrink-0">
          <Code2 size="22" class="text-[#3396F4]" />
          {{ problemTitleForViewing }}
        </h1>
        <div class="flex items-center gap-2 ml-auto">
          <button
            @click="copyCode"
            class="flex items-center gap-2 px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition"
          >
            <Clipboard size="18" />
            <span v-if="!copied">코드 복사</span>
            <span v-else>복사 완료!</span>
          </button>
          <button
            @click="goBack"
            class="flex items-center gap-2 px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition"
          >
            <ArrowLeft size="18" />
            뒤로가기
          </button>
        </div>
      </div>
    </header>

    <!-- Code Content -->
    <main class="flex-1 overflow-auto">
      <div class="bg-[#1e1e1e] min-h-full">
        <pre
          ref="codeBlockRef"
          class="text-gray-300 font-mono text-sm p-6 leading-relaxed whitespace-pre-wrap"
        ><code>{{ codeForViewing }}</code></pre>
      </div>
    </main>
  </div>
</template>
