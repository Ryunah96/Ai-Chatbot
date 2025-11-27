<script setup>
import { ref, nextTick } from 'vue'

const props = defineProps({
  userInfo: {
    type: Object,
    required: true,
  },
})

const messages = ref([
  {
    id: 1,
    text: `${props.userInfo.name}님, 안녕하세요! SSAFY 생활과 관련된 질문을 자유롭게 물어보세요.`,
    sender: 'bot',
    timestamp: new Date(),
  },
])
const inputText = ref('')
const messageListRef = ref(null)

function addMessage(text, sender) {
  messages.value.push({
    id: Date.now() + Math.random(),
    text,
    sender,
    timestamp: new Date(),
  })
  nextTick(() => {
    if (messageListRef.value) {
      messageListRef.value.scrollTop = messageListRef.value.scrollHeight
    }
  })
}

function handleSend() {
  if (!inputText.value.trim()) return
  const userText = inputText.value.trim()
  addMessage(userText, 'user')
  inputText.value = ''

  // 아주 간단한 데모 응답
  const lower = userText.toLowerCase()
  let reply = '질문을 이해하지 못했어요. 조금 더 구체적으로 질문해 줄 수 있나요?'

  if (lower.includes('출결') || lower.includes('지각')) {
    reply = '출결 페이지에서 지각/결석/조퇴 기록을 관리할 수 있어요.'
  } else if (lower.includes('시험') || lower.includes('평가')) {
    reply = '평가관리 메뉴에서 점수와 합격 여부를 확인하고 기록할 수 있습니다.'
  } else if (lower.includes('일정') || lower.includes('스케줄')) {
    reply = '일정관리 메뉴에서 프로젝트, 알고리즘 스터디, 시험 일정을 정리해보세요.'
  } else if (lower.includes('알고리즘')) {
    reply = '알고리즘 관리 메뉴에서 푼 문제 목록과 복습이 필요한 문제를 관리해보는 건 어떨까요?' 
  }

  setTimeout(() => {
    addMessage(reply, 'bot')
  }, 400)
}
</script>

<template>
  <div class="max-w-4xl mx-auto h-[calc(100vh-6rem)] flex flex-col bg-white rounded-xl shadow-sm border border-slate-200">
    <div class="px-4 py-3 border-b border-slate-200 flex items-center justify-between">
      <div>
        <h2 class="text-sm font-semibold">AI 챗봇</h2>
        <p class="text-xs text-slate-500 mt-1">
          SSAFY 일정, 출결, 평가, 알고리즘 학습 등 무엇이든 물어보세요.
        </p>
      </div>
    </div>

    <div ref="messageListRef" class="flex-1 overflow-y-auto px-4 py-3 space-y-3 bg-slate-50">
      <div
        v-for="msg in messages"
        :key="msg.id"
        class="flex"
        :class="msg.sender === 'user' ? 'justify-end' : 'justify-start'"
      >
        <div
          class="max-w-[80%] rounded-2xl px-3 py-2 text-sm shadow-sm"
          :class="msg.sender === 'user' ? 'bg-blue-600 text-white rounded-br-none' : 'bg-white text-slate-900 rounded-bl-none'"
        >
          <p class="whitespace-pre-wrap break-words">{{ msg.text }}</p>
          <p class="mt-1 text-[10px] opacity-70">
            {{ new Date(msg.timestamp).toLocaleTimeString('ko-KR', { hour: '2-digit', minute: '2-digit' }) }}
          </p>
        </div>
      </div>
    </div>

    <form class="p-3 border-t border-slate-200 flex gap-2" @submit.prevent="handleSend">
      <input
        v-model="inputText"
        type="text"
        class="flex-1 px-3 py-2 rounded-md border border-slate-300 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        placeholder="예: 이번 주 알고리즘 공부 계획 좀 짜줄래?"
      />
      <button
        type="submit"
        class="px-4 py-2 rounded-md bg-blue-600 text-white text-sm font-medium hover:bg-blue-700 transition"
      >
        전송
      </button>
    </form>
  </div>
</template>