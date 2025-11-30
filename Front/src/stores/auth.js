import { ref } from 'vue'
import api from '../api'

// Global auth state
const currentUser = ref(null)
const isLoggedIn = ref(false)

export function useAuth() {
    const login = async (email, password) => {
        try {
            const response = await api.post('/auth/login/', { email, password })
            if (response.data.student) {
                currentUser.value = response.data.student
                isLoggedIn.value = true
                // Store in localStorage
                localStorage.setItem('currentUser', JSON.stringify(response.data.student))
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
    }

    const checkAuth = () => {
        const stored = localStorage.getItem('currentUser')
        if (stored) {
            currentUser.value = JSON.parse(stored)
            isLoggedIn.value = true
        }
    }

    return {
        currentUser,
        isLoggedIn,
        login,
        signup,
        logout,
        checkAuth
    }
}
