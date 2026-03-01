<template>
    <div style="font-family: 'Orbitron', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #0a0a1a; min-height: 100vh; position: relative; overflow: hidden;">
        <!-- 粒子背景 -->
        <div id="particles-rooms" style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; z-index: 0; pointer-events: none;"></div>

        <!-- 扫描线效果 -->
        <div style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: repeating-linear-gradient(0deg, rgba(0, 255, 255, 0.03) 0px, rgba(0, 255, 255, 0.03) 1px, transparent 1px, transparent 2px); z-index: 1; pointer-events: none;"></div>

        <!-- 网格背景 -->
        <div style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; background-image: linear-gradient(rgba(0, 255, 255, 0.1) 1px, transparent 1px), linear-gradient(90deg, rgba(0, 255, 255, 0.1) 1px, transparent 1px); background-size: 50px 50px; z-index: 0; animation: gridMove 20s linear infinite;"></div>

        <!-- 导航栏 -->
        <div style="background: rgba(10, 20, 40, 0.85); padding: 15px 30px; box-shadow: 0 0 15px rgba(0, 255, 255, 0.2); display: flex; justify-content: space-between; align-items: center; position: sticky; top: 0; z-index: 100; border-bottom: 1px solid rgba(0, 255, 255, 0.2); backdrop-filter: blur(10px);">
            <div :style="{ fontSize: 24, fontWeight: 700, color: '#00ffff', textShadow: '0 0 10px #00ffff', letterSpacing: '2px' }">TianChat</div>
            <div style="display: flex; align-items: center; gap: 15px;">
                <div v-if="user" :style="{ width: 40, height: 40, background: 'linear-gradient(135deg, #00ffff 0%, #0080ff 100%)', borderRadius: '50%', display: 'flex', alignItems: center, justifyContent: center, color: '#0a0a1a', fontWeight: 600, fontSize: 16, boxShadow: '0 0 10px rgba(0, 255, 255, 0.5)' }">
                    {{ user.username.charAt(0).toUpperCase() }}
                </div>
                <span v-if="user" :style="{ fontWeight: 600, color: '#00ffff', textShadow: '0 0 5px rgba(0, 255, 255, 0.5)' }">{{ user.username }}</span>
                <button @click="handleLogout" :style="{ padding: '8px 16px', background: 'rgba(255, 51, 102, 0.2)', color: '#ff3366', border: '1px solid rgba(255, 51, 102, 0.4)', borderRadius: 6, fontWeight: 500, cursor: 'pointer', transition: 'all 0.3s ease', textTransform: 'uppercase', letterSpacing: '1px' }">退出</button>
            </div>
        </div>

        <div :style="{ maxWidth: 1200, margin: '0 auto', padding: '30px 20px', position: 'relative', zIndex: 10 }">
            <!-- 创建房间按钮 -->
            <div style="text-align: center; margin-bottom: 30px;">
                <button @click="router.push('/chat')" :style="{ padding: '14px 32px', background: 'linear-gradient(135deg, #00ffff 0%, #0080ff 100%)', color: '#0a0a1a', border: 'none', borderRadius: 8, fontSize: 16, fontWeight: 600, cursor: 'pointer', transition: 'all 0.3s ease', textTransform: 'uppercase', letterSpacing: '2px' }">
                    进入聊天室
                </button>
            </div>

            <!-- 加载状态 -->
            <div v-if="loading" style="display: flex; align-items: center; justify-content: center; gap: 10px; padding: 40px; color: #00ffff;">
                <div style="width: 30px; height: 30px; border: 3px solid rgba(0, 255, 255, 0.3); border-top-color: #00ffff; border-radius: 50%; animation: spin 0.8s linear infinite;"></div>
                <span>加载中...</span>
            </div>

            <!-- 房间列表 -->
            <div v-else-if="rooms.length > 0" :style="{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: 20, marginBottom: 30 }">
                <div v-for="room in rooms" :key="room.room_id" @click="enterRoom(room.room_id)" :style="{ background: 'rgba(10, 20, 40, 0.8)', borderRadius: 12, padding: 25, boxShadow: '0 0 15px rgba(0, 255, 255, 0.2)', transition: 'all 0.3s ease', cursor: 'pointer', border: '1px solid rgba(0, 255, 255, 0.2)', backdropFilter: 'blur(10px)' }">
                    <div :style="{ display: 'flex', alignItems: 'flex-start', gap: 15, marginBottom: 15 }">
                        <div :style="{ width: 50, height: 50, background: 'linear-gradient(135deg, #00ffff 0%, #0080ff 100%)', borderRadius: 12, display: 'flex', alignItems: center, justifyContent: center, color: '#0a0a1a', fontSize: 24, flexShrink: 0, boxShadow: '0 0 15px rgba(0, 255, 255, 0.5)' }">#</div>
                        <div style="flex: 1; min-width: 0;">
                            <div :style="{ fontSize: 18, fontWeight: 600, color: '#00ffff', marginBottom: 5, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', textShadow: '0 0 5px rgba(0, 255, 255, 0.5)' }">{{ room.name }}</div>
                            <div :style="{ fontSize: 13, color: 'rgba(0, 255, 255, 0.7)', fontWeight: 500 }">{{ room.category || '通用' }}</div>
                        </div>
                    </div>
                    <div :style="{ fontSize: 14, color: 'rgba(0, 255, 255, 0.8)', lineHeight: 1.5, marginBottom: 15, display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical', overflow: 'hidden' }">
                        {{ room.description || '暂无描述' }}
                    </div>
                    <div :style="{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', paddingTop: 15, borderTop: '1px solid rgba(0, 255, 255, 0.2)' }">
                        <div :style="{ display: 'flex', alignItems: 'center', gap: 6, fontSize: 14, color: 'rgba(0, 255, 255, 0.7)' }">
                            <span>👥</span>
                            <span>{{ room.member_count }} 成员</span>
                        </div>
                        <button @click.stop="enterRoom(room.room_id)" :style="{ padding: '8px 20px', background: 'linear-gradient(135deg, #00ffff 0%, #0080ff 100%)', color: '#0a0a1a', border: 'none', borderRadius: 6, fontWeight: 600, cursor: 'pointer', textTransform: 'uppercase', letterSpacing: '1px', transition: 'all 0.3s ease' }">进入</button>
                    </div>
                </div>
            </div>

            <!-- 空状态 -->
            <div v-else :style="{ textAlign: 'center', padding: '60px 20px', color: 'rgba(0, 255, 255, 0.6)' }">
                <div :style="{ fontSize: 64, marginBottom: 20 }">🏠</div>
                <div :style="{ fontSize: 18, marginBottom: 10, color: '#00ffff' }">没有找到房间</div>
                <div :style="{ fontSize: 14, marginTop: 10 }">尝试创建一个新房间</div>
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
const rooms = ref([])

onMounted(async () => {
    await checkAuth()
    if (user.value) {
        await loadRooms()
    }
    generateParticles()
})

// 生成粒子背景
function generateParticles() {
    const particlesContainer = document.getElementById('particles-rooms')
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

async function checkAuth() {
    await authStore.fetchUser()
    if (!authStore.isAuthenticated) {
        router.push('/login')
        return
    }
    user.value = authStore.user
    loading.value = false
}

async function loadRooms() {
    const token = authStore.token
    loading.value = true

    try {
        const response = await fetch('/api/rooms?page_size=50', {
            headers: { 'Authorization': `Bearer ${token}` }
        })

        if (response.ok) {
            const data = await response.json()
            rooms.value = data.rooms
        }
    } catch (error) {
        console.error('Failed to load rooms:', error)
    } finally {
        loading.value = false
    }
}

function enterRoom(roomId) {
    router.push(`/chat?room=${roomId}`)
}

function handleLogout() {
    authStore.logout()
    router.push('/login')
}
</script>

<style>
@keyframes spin {
    to { transform: rotate(360deg); }
}

@keyframes gridMove {
    0% { transform: perspective(500px) rotateX(60deg) translateY(0); }
    100% { transform: perspective(500px) rotateX(60deg) translateY(50px); }
}

@keyframes float {
    0% { transform: translateY(100vh) rotate(0deg); opacity: 0; }
    10% { opacity: 0.6; }
    90% { opacity: 0.6; }
    100% { transform: translateY(-100vh) rotate(720deg); opacity: 0; }
}
</style>
