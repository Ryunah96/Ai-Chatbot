<script setup lang="ts">
import { ref, reactive, onMounted, nextTick } from "vue"

// props
const props = defineProps<{
  userData: {
    name: string
    region: string
    class: string
    title: string
    titleRank: number
    attendanceRate: number
  }
}>()

interface Message {
  id: number
  text: string
  sender: "user" | "bot"
  timestamp: Date
}

const messages = reactive<Message[]>([
  {
    id: 1,
    text: `안녕하세요, ${props.userData.name}님! 👋  
오늘도 열공하는 14기 · ${props.userData.region} ${props.userData.class} 교육생이시네요!  
무엇을 도와드릴까요?`,
    sender: "bot",
    timestamp: new Date(),
  },
])

const inputValue = ref("")
const messagesEndRef = ref<HTMLElement | null>(null)

// scroll to bottom
const scrollToBottom = () => {
  nextTick(() => {
    messagesEndRef.value?.scrollIntoView({ behavior: "smooth" })
  })
}
onMounted(scrollToBottom)

// send message
const handleSend = () => {
  if (!inputValue.value.trim()) return

  const newUserMsg: Message = {
    id: messages.length + 1,
    text: inputValue.value,
    sender: "user",
    timestamp: new Date(),
  }

  messages.push(newUserMsg)
  const sendText = inputValue.value
  inputValue.value = ""
  scrollToBottom()

  // bot reply
  setTimeout(() => {
    const reply = generateBotResponse(sendText)
    const botMsg: Message = {
      id: messages.length + 1,
      text: reply,
      sender: "bot",
      timestamp: new Date(),
    }
    messages.push(botMsg)
    scrollToBottom()
  }, 600)
}

// bot response logic
const generateBotResponse = (text: string) => {
  const t = text.toLowerCase()
  if (t.includes("출석") || t.includes("출결")) {
    return `📊 ${props.userData.name}님의 출결 현황입니다:

출석: 42회
지각: 7회
결석: 1회
출석률: ${props.userData.attendanceRate}%`
  }
  if (t.includes("평가") || t.includes("점수")) {
    return `📝 최근 평가:
Java: 95점
알고리즘: 88점
DB: 92점

평균 91점! 최고에요 🎉`
  }
  if (t.includes("알고리즘")) {
    return `💻 알고리즘 활동:
이번 주 12문제 / 이번 달 47문제 👏`
  }
  if (t.includes("일정")) {
    return `📅 이번 주 일정:
월: 알고리즘 라이브 09:00
화: 프로젝트 발표
금: 주간 평가`
  }
  return `무엇을 도와드릴까요? 🤗  
- 출석 기록  
- 평가 점수  
- 알고리즘    
- 일정 관리`
}

const quickActions = [
  "나 출석 기록 알려줘",
  "이번 주 일정 뭐야?",
  "최근 평가 점수 보여줘",
  "알고리즘 몇 문제 풀었어?",
]
</script>

<template>
  <div class="max-w-5xl mx-auto">
    <!-- Profile Banner -->
    <div class="bg-gradient-to-r from-[#3396F4] to-[#1976D2] rounded-2xl shadow-xl p-8 mb-6 text-white">
      <div class="flex flex-col md:flex-row items-center gap-6">
        <!-- Character -->
        <div class="relative">
          <div class="w-32 h-32 bg-white/20 rounded-full backdrop-blur-md flex items-center justify-center text-6xl border-4 border-white/30">
            {{ props.userData.title.includes("지각") ? "⏰" : "🎓" }}
          </div>
          <div class="absolute -bottom-2 -right-2 bg-yellow-400 text-yellow-900 px-3 py-1 rounded-full text-xs shadow-lg">
            Lv. 14
          </div>
        </div>

        <!-- Text Info -->
        <div class="flex-1 text-center md:text-left">
          <h2 class="text-2xl flex items-center justify-center md:justify-start gap-2">
            🏆 칭호: {{ props.userData.title }}
          </h2>
          <p class="text-blue-100 mt-1">
            상위 {{ props.userData.titleRank }}% 지각 기록이에요! 😅
          </p>

          <div class="flex flex-wrap gap-3 justify-center md:justify-start mt-4">
            <span class="bg-white/20 px-4 py-2 rounded-lg backdrop-blur-md text-sm flex items-center gap-2">
              📈 출석률 {{ props.userData.attendanceRate }}%
            </span>
            <span class="bg-white/20 px-4 py-2 rounded-lg backdrop-blur-md text-sm flex items-center gap-2">
              📍 {{ props.userData.region }} {{ props.userData.class }}
            </span>
          </div>
        </div>
      </div>
    </div>

    <!-- Greeting -->
    <div class="bg-white rounded-xl shadow-md p-6 mb-6">
      <h3 class="text-xl text-gray-800 mb-2">
        안녕하세요, {{ props.userData.name }}님! 👋
      </h3>
      <p class="text-gray-600">
        오늘도 열공하는 14기 · {{ props.userData.region }} {{ props.userData.class }} 교육생이시네요!
        무엇을 도와드릴까요?
      </p>
    </div>

    <!-- Chat Box -->
    <div class="bg-white rounded-xl shadow-lg overflow-hidden">

      <!-- Quick Questions -->
      <div class="bg-gray-50 border-b border-gray-200 p-4">
        <p class="text-sm text-gray-600 mb-3">💡 빠른 질문:</p>
        <div class="flex flex-wrap gap-2">
          <button
            v-for="q in quickActions"
            :key="q"
            @click="inputValue = q"
            class="px-3 py-1.5 bg-white border border-gray-300 rounded-lg text-sm text-gray-700 hover:bg-[#3396F4] hover:text-white hover:border-[#3396F4]"
          >
            {{ q }}
          </button>
        </div>
      </div>

      <!-- Messages -->
      <div class="h-[450px] overflow-y-auto p-6 space-y-4">
        <div
          v-for="m in messages"
          :key="m.id"
          :class="m.sender === 'user' ? 'flex justify-end' : 'flex justify-start'"
        >
          <div
            :class="[
              'max-w-[70%] rounded-2xl px-4 py-3 whitespace-pre-wrap',
              m.sender === 'user'
                ? 'bg-[#3396F4] text-white'
                : 'bg-gray-100 text-gray-800'
            ]"
          >
            <p>{{ m.text }}</p>
            <p class="text-xs mt-1" :class="m.sender === 'user' ? 'text-blue-100' : 'text-gray-500'">
              {{ m.timestamp.toLocaleTimeString('ko-KR',{hour:'2-digit', minute:'2-digit'}) }}
            </p>
          </div>
        </div>
        <div ref="messagesEndRef" />
      </div>

      <!-- Input -->
      <div class="border-t border-gray-200 p-4 bg-gray-50">
        <div class="flex gap-2">
          <input
            v-model="inputValue"
            @keyup.enter="handleSend"
            placeholder="메시지를 입력하세요..."
            class="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-[#3396F4] outline-none"
          />
          <button
            @click="handleSend"
            class="bg-[#3396F4] text-white p-3 rounded-lg hover:bg-[#1976D2] transition"
          >
            ➤
          </button>
        </div>
      </div>

    </div>
  </div>
</template>
