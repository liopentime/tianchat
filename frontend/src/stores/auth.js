import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import * as authApi from '@/api/auth'

export const useAuthStore = defineStore('auth', () => {
    // 使用 sessionStorage 替代 localStorage，避免多标签页共享token
    // sessionStorage 只在当前标签页有效，每个标签页独立
    const token = ref(sessionStorage.getItem('token') || '')
    const user = ref(null)
    const loading = ref(false)

    const isAuthenticated = computed(() => !!token.value)

    async function login(credentials) {
        loading.value = true
        try {
            const data = await authApi.login(credentials)
            token.value = data.access_token
            sessionStorage.setItem('token', data.access_token)
            await fetchUser()
            return { success: true }
        } catch (error) {
            return { success: false, error: error.message }
        } finally {
            loading.value = false
        }
    }

    async function register(userData) {
        loading.value = true
        try {
            const data = await authApi.register(userData)
            token.value = data.access_token
            sessionStorage.setItem('token', data.access_token)
            await fetchUser()
            return { success: true }
        } catch (error) {
            return { success: false, error: error.message }
        } finally {
            loading.value = false
        }
    }

    async function fetchUser() {
        if (!token.value) return

        loading.value = true
        try {
            user.value = await authApi.fetchUser(token.value)
        } catch (error) {
            logout()
        } finally {
            loading.value = false
        }
    }

    function logout() {
        token.value = ''
        user.value = null
        sessionStorage.removeItem('token')
    }

    return {
        token,
        user,
        loading,
        isAuthenticated,
        login,
        register,
        fetchUser,
        logout
    }
})
