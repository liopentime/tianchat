<template>
    <div style="font-family: 'Orbitron', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #0a0a1a; min-height: 100vh; display: flex; align-items: center; justify-content: center; position: relative; overflow: hidden;">
        <!-- 粒子背景 -->
        <div id="particles-home" style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; z-index: 0; pointer-events: none;"></div>

        <!-- 扫描线效果 -->
        <div style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: repeating-linear-gradient(0deg, rgba(0, 255, 255, 0.03) 0px, rgba(0, 255, 255, 0.03) 1px, transparent 1px, transparent 2px); z-index: 1; pointer-events: none;"></div>

        <!-- 网格背景 -->
        <div style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; background-image: linear-gradient(rgba(0, 255, 255, 0.1) 1px, transparent 1px), linear-gradient(90deg, rgba(0, 255, 255, 0.1) 1px, transparent 1px); background-size: 50px 50px; z-index: 0; animation: gridMove 20s linear infinite;"></div>

        <div style="background: rgba(10, 20, 40, 0.85); padding: 60px 40px; border-radius: 12px; box-shadow: 0 0 20px rgba(0, 255, 255, 0.3), 0 0 40px rgba(0, 255, 255, 0.2), inset 0 0 20px rgba(0, 255, 255, 0.1); width: 100%; max-width: 500px; text-align: center; position: relative; z-index: 10; border: 1px solid rgba(0, 255, 255, 0.3); backdrop-filter: blur(10px);">
            <h1 style="font-size: 48px; font-weight: 700; color: #00ffff; text-shadow: 0 0 10px #00ffff, 0 0 20px #00ffff, 0 0 30px #00ffff; margin-bottom: 10px; letter-spacing: 3px;">TianChat</h1>

            <div v-if="loading" style="display: flex; align-items: center; justify-content: center; gap: 10px; color: #00ffff;">
                <div style="width: 20px; height: 20px; border: 2px solid rgba(0, 255, 255, 0.3); border-top-color: #00ffff; border-radius: 50%; animation: spin 0.8s linear infinite;"></div>
                <span>加载中...</span>
            </div>

            <div v-else-if="user">
                <p style="color: #00ffff; font-size: 18px; margin-bottom: 30px; text-shadow: 0 0 5px rgba(0, 255, 255, 0.5);">欢迎回来！</p>

                <div style="background: rgba(0, 20, 40, 0.6); border-radius: 8px; padding: 20px; margin-bottom: 30px; border: 1px solid rgba(0, 255, 255, 0.2);">
                    <div style="width: 80px; height: 80px; background: linear-gradient(135deg, #00ffff 0%, #0080ff 100%); border-radius: 50%; margin: 0 auto 15px; display: flex; align-items: center; justify-content: center; color: #0a0a1a; font-size: 32px; font-weight: 600; box-shadow: 0 0 20px rgba(0, 255, 255, 0.5);">
                        {{ user.username.charAt(0).toUpperCase() }}
                    </div>
                    <div style="font-size: 24px; font-weight: 600; color: #00ffff; margin-bottom: 5px; text-shadow: 0 0 5px rgba(0, 255, 255, 0.5);">{{ user.username }}</div>
                    <div style="font-size: 14px; color: rgba(0, 255, 255, 0.7);">{{ user.email }}</div>
                </div>

                <button @click="enterChat" style="display: block; width: 100%; padding: 14px; border: none; border-radius: 8px; font-size: 16px; font-weight: 600; cursor: pointer; transition: all 0.3s ease; margin-bottom: 15px; background: linear-gradient(135deg, #00ffff 0%, #0080ff 100%); color: #0a0a1a; text-transform: uppercase; letter-spacing: 2px;">
                    进入聊天室
                </button>

                <button @click="browseRooms" style="display: block; width: 100%; padding: 14px; border: 1px solid rgba(0, 255, 255, 0.4); border-radius: 8px; font-size: 16px; font-weight: 600; cursor: pointer; transition: all 0.3s ease; margin-bottom: 15px; background: rgba(0, 255, 255, 0.1); color: #00ffff; text-transform: uppercase; letter-spacing: 2px;">
                    浏览房间大厅
                </button>

                <button @click="handleLogout" style="display: block; width: 100%; padding: 14px; border: 1px solid rgba(255, 51, 102, 0.4); border-radius: 8px; font-size: 16px; font-weight: 600; cursor: pointer; transition: all 0.3s ease; background: rgba(255, 51, 102, 0.1); color: #ff3366; text-transform: uppercase; letter-spacing: 2px;">
                    退出登录
                </button>
            </div>

            <div v-if="message" :style="{ padding: '12px', borderRadius: '8px', marginBottom: '20px', textAlign: 'center', fontSize: '14px', animation: 'messageFadeIn 0.3s ease', background: message.type === 'success' ? 'rgba(0, 255, 136, 0.2)' : 'rgba(255, 51, 102, 0.2)', color: message.type === 'success' ? '#00ff88' : '#ff3366', border: `1px solid ${message.type === 'success' ? 'rgba(0, 255, 136, 0.3)' : 'rgba(255, 51, 102, 0.3)'}` }">
                {{ message.text }}
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const user = ref(null)
const loading = ref(true)
const message = ref(null)

onMounted(async () => {
    await checkAuth()
})

async function checkAuth() {
    await authStore.fetchUser()
    if (!authStore.isAuthenticated) {
        router.push('/login')
        return
    }
    user.value = authStore.user
    loading.value = false
}

function enterChat() {
    router.push('/chat')
}

function browseRooms() {
    router.push('/rooms')
}

function handleLogout() {
    authStore.logout()
    message.value = { type: 'success', text: '已退出登录' }
    setTimeout(() => {
        router.push('/login')
    }, 1000)
}

// 生成粒子背景
function generateParticles() {
    const particlesContainer = document.getElementById('particles-home')
    if (!particlesContainer) return

    const particleCount = 50

    for (let i = 0; i < particleCount; i++) {
        const particle = document.createElement('div')

        const size = Math.random() * 4 + 1
        const left = Math.random() * 100
        const delay = Math.random() * 15
        const duration = Math.random() * 10 + 10

        particle.style.cssText = `
            position: absolute;
            background: #00ffff;
            border-radius: 50%;
            animation: float ${duration}s infinite linear;
            opacity: 0.6;
            width: ${size}px;
            height: ${size}px;
            left: ${left}%;
            animation-delay: ${delay}s;
        `

        particlesContainer.appendChild(particle)
    }
}

onMounted(async () => {
    await checkAuth()
    generateParticles()
})
</script>

<style>
@keyframes spin {
    to { transform: rotate(360deg); }
}

@keyframes gridMove {
    0% { transform: perspective(500px) rotateX(60deg) translateY(0); }
    100% { transform: perspective(500px) rotateX(60deg) translateY(50px); }
}

@keyframes messageFadeIn {
    from { opacity: 0; transform: translateY(-10px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes float {
    0% { transform: translateY(100vh) rotate(0deg); opacity: 0; }
    10% { opacity: 0.6; }
    90% { opacity: 0.6; }
    100% { transform: translateY(-100vh) rotate(720deg); opacity: 0; }
}
</style>
