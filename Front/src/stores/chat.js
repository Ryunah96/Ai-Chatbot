import { ref } from 'vue'
import api from '../api'

// Global chat state
const sessions = ref([])
const currentSessionId = ref('')
const isLoadingSessions = ref(false)

export function useChat() {
    const fetchSessions = async () => {
        isLoadingSessions.value = true
        try {
            const response = await api.get('/chat/history/')
            sessions.value = response.data
        } catch (error) {
            console.error('Failed to fetch chat sessions:', error)
        } finally {
            isLoadingSessions.value = false
        }
    }

    const deleteSession = async (sessionId) => {
        try {
            await api.delete(`/chat/session/delete/${sessionId}/`)
            sessions.value = sessions.value.filter(s => s.session_id !== sessionId)
            if (currentSessionId.value === sessionId) {
                currentSessionId.value = ''
            }
            return { success: true }
        } catch (error) {
            console.error('Failed to delete session:', error)
            return { success: false, error }
        }
    }

    const setSessionId = (id) => {
        currentSessionId.value = id
    }

    const resetChatState = () => {
        sessions.value = []
        currentSessionId.value = ''
    }

    return {
        sessions,
        currentSessionId,
        isLoadingSessions,
        fetchSessions,
        deleteSession,
        setSessionId,
        resetChatState
    }
}
