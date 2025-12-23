import { ref } from 'vue'
import api from '../api'
import { useChat } from './chat'

// Global auth state
const currentUser = ref(null)
const isLoggedIn = ref(false)

// State for code viewer
const codeForViewing = ref(localStorage.getItem('codeForViewing') || '')
const problemTitleForViewing = ref(localStorage.getItem('problemTitleForViewing') || '')

export function useAuth() {
    const login = async (email, password) => {
        try {
            const response = await api.post('/auth/login/', { email, password })
            if (response.data.student) {
                currentUser.value = response.data.student
                isLoggedIn.value = true
                // Store in localStorage
                localStorage.setItem('currentUser', JSON.stringify(response.data.student))
                if (response.data.token) {
                    localStorage.setItem('accessToken', response.data.token)
                }
                return { success: true, user: response.data.student }
            }
        } catch (error) {
            console.error('Login error:', error)
            return { success: false, error: error.response?.data?.error || 'Login failed' }
        }
    }

    const signup = async (signupData) => {
        try {
            const response = await api.post('/auth/signup/', signupData)
            if (response.data.student) {
                // Auto-login after signup
                currentUser.value = response.data.student
                isLoggedIn.value = true
                localStorage.setItem('currentUser', JSON.stringify(response.data.student))
                if (response.data.token) {
                    localStorage.setItem('accessToken', response.data.token)
                }
                return { success: true, user: response.data.student }
            }
        } catch (error) {
            console.error('Signup error:', error)
            return { success: false, error: error.response?.data || 'Signup failed' }
        }
    }

    const logout = () => {
        currentUser.value = null
        isLoggedIn.value = false
        localStorage.removeItem('currentUser')
        localStorage.removeItem('accessToken')
        clearCodeForViewing() // Clean up code view data on logout

        // Reset chat state
        const { resetChatState } = useChat()
        resetChatState()
    }

    const checkAuth = () => {
        const storedUser = localStorage.getItem('currentUser')
        const storedToken = localStorage.getItem('accessToken')

        if (storedUser && storedToken) {
            currentUser.value = JSON.parse(storedUser)
            isLoggedIn.value = true
        } else {
            // Invalidate if data is incomplete
            logout()
        }
    }

    const setCodeForViewing = (code, title) => {
        codeForViewing.value = code
        problemTitleForViewing.value = title
        localStorage.setItem('codeForViewing', code)
        localStorage.setItem('problemTitleForViewing', title)
    }

    const clearCodeForViewing = () => {
        codeForViewing.value = ''
        problemTitleForViewing.value = ''
        localStorage.removeItem('codeForViewing')
        localStorage.removeItem('problemTitleForViewing')
    }

    return {
        currentUser,
        isLoggedIn,
        login,
        signup,
        logout,
        checkAuth,
        codeForViewing,
        problemTitleForViewing,
        setCodeForViewing,
        clearCodeForViewing,
    }
}
