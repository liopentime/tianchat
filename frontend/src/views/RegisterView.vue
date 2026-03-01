<template>
    <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #0a0a1a; height: 100vh; display: flex; align-items: center; justify-content: center; overflow: hidden; position: relative;">
        <!-- 粒子背景 -->
        <div id="particles-register" style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; z-index: 0; pointer-events: none;"></div>

        <!-- 扫描线效果 -->
        <div style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: repeating-linear-gradient(0deg, rgba(0, 255, 255, 0.03) 0px, rgba(0, 255, 255, 0.03) 1px, transparent 1px, transparent 2px); z-index: 1; pointer-events: none;"></div>

        <!-- 网格背景 -->
        <div style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; background-image: linear-gradient(rgba(0, 255, 255, 0.1) 1px, transparent 1px), linear-gradient(90deg, rgba(0, 255, 255, 0.1) 1px, transparent 1px); background-size: 50px 50px; z-index: 0; animation: gridMove 20s linear infinite;"></div>

        <div style="background: rgba(10, 20, 40, 0.85); padding: 40px; border-radius: 12px; box-shadow: 0 0 20px rgba(0, 255, 255, 0.3), 0 0 40px rgba(0, 255, 255, 0.2), inset 0 0 20px rgba(0, 255, 255, 0.1); width: 100%; max-width: 450px; position: relative; z-index: 10; border: 1px solid rgba(0, 255, 255, 0.3); backdrop-filter: blur(10px);">
            <h1 style="text-align: center; color: #00ffff; margin-bottom: 30px; font-size: 28px; font-weight: 600; text-shadow: 0 0 10px #00ffff, 0 0 20px #00ffff; letter-spacing: 2px; position: relative;">用户注册</h1>

            <div v-if="message" :style="{ padding: '12px', borderRadius: '8px', marginBottom: '20px', textAlign: 'center', fontSize: '14px', animation: 'messageFadeIn 0.3s ease', background: message.type === 'success' ? 'rgba(0, 255, 136, 0.2)' : 'rgba(255, 51, 102, 0.2)', color: message.type === 'success' ? '#00ff88' : '#ff3366', border: `1px solid ${message.type === 'success' ? 'rgba(0, 255, 136, 0.3)' : 'rgba(255, 51, 102, 0.3)'}` }">
                {{ message.text }}
            </div>

            <form @submit.prevent="handleRegister">
                <div style="margin-bottom: 20px; position: relative;">
                    <label style="display: block; color: #00ffff; margin-bottom: 8px; font-size: 14px; font-weight: 500; text-transform: uppercase; letter-spacing: 1px; text-shadow: 0 0 5px rgba(0, 255, 255, 0.5);">用户名</label>
                    <input v-model="form.username" type="text" :style="{ width: '100%', padding: '12px 16px', background: 'rgba(0, 20, 40, 0.8)', border: '1px solid rgba(0, 255, 255, 0.3)', borderRadius: '8px', fontSize: '16px', transition: 'all 0.3s ease', color: '#ffffff' }" placeholder="请输入用户名" />
                    <div v-if="errors.username" style="color: #ff3366; font-size: 12px; margin-top: 5px; text-shadow: 0 0 5px rgba(255, 51, 102, 0.5);">{{ errors.username }}</div>
                </div>

                <div style="margin-bottom: 20px; position: relative;">
                    <label style="display: block; color: #00ffff; margin-bottom: 8px; font-size: 14px; font-weight: 500; text-transform: uppercase; letter-spacing: 1px; text-shadow: 0 0 5px rgba(0, 255, 255, 0.5);">手机号</label>
                    <input v-model="form.phone" type="text" maxlength="11" :style="{ width: '100%', padding: '12px 16px', background: 'rgba(0, 20, 40, 0.8)', border: '1px solid rgba(0, 255, 255, 0.3)', borderRadius: '8px', fontSize: '16px', transition: 'all 0.3s ease', color: '#ffffff' }" placeholder="请输入手机号" />
                    <div v-if="errors.phone" style="color: #ff3366; font-size: 12px; margin-top: 5px; text-shadow: 0 0 5px rgba(255, 51, 102, 0.5);">{{ errors.phone }}</div>
                </div>

                <div style="margin-bottom: 20px; position: relative;">
                    <label style="display: block; color: #00ffff; margin-bottom: 8px; font-size: 14px; font-weight: 500; text-transform: uppercase; letter-spacing: 1px; text-shadow: 0 0 5px rgba(0, 255, 255, 0.5);">邮箱</label>
                    <input v-model="form.email" type="email" :style="{ width: '100%', padding: '12px 16px', background: 'rgba(0, 20, 40, 0.8)', border: '1px solid rgba(0, 255, 255, 0.3)', borderRadius: '8px', fontSize: '16px', transition: 'all 0.3s ease', color: '#ffffff' }" placeholder="请输入邮箱" />
                    <div v-if="errors.email" style="color: #ff3366; font-size: 12px; margin-top: 5px; text-shadow: 0 0 5px rgba(255, 51, 102, 0.5);">{{ errors.email }}</div>
                </div>

                <div style="margin-bottom: 20px; position: relative;">
                    <label style="display: block; color: #00ffff; margin-bottom: 8px; font-size: 14px; font-weight: 500; text-transform: uppercase; letter-spacing: 1px; text-shadow: 0 0 5px rgba(0, 255, 255, 0.5);">密码</label>
                    <input v-model="form.password" type="password" :style="{ width: '100%', padding: '12px 16px', background: 'rgba(0, 20, 40, 0.8)', border: '1px solid rgba(0, 255, 255, 0.3)', borderRadius: '8px', fontSize: '16px', transition: 'all 0.3s ease', color: '#ffffff' }" placeholder="请输入密码（至少6位）" />
                    <div v-if="errors.password" style="color: #ff3366; font-size: 12px; margin-top: 5px; text-shadow: 0 0 5px rgba(255, 51, 102, 0.5);">{{ errors.password }}</div>
                </div>

                <div style="margin-bottom: 20px; position: relative;">
                    <label style="display: block; color: #00ffff; margin-bottom: 8px; font-size: 14px; font-weight: 500; text-transform: uppercase; letter-spacing: 1px; text-shadow: 0 0 5px rgba(0, 255, 255, 0.5);">确认密码</label>
                    <input v-model="form.confirmPassword" type="password" :style="{ width: '100%', padding: '12px 16px', background: 'rgba(0, 20, 40, 0.8)', border: '1px solid rgba(0, 255, 255, 0.3)', borderRadius: '8px', fontSize: '16px', transition: 'all 0.3s ease', color: '#ffffff' }" placeholder="请再次输入密码" />
                    <div v-if="errors.confirmPassword" style="color: #ff3366; font-size: 12px; margin-top: 5px; text-shadow: 0 0 5px rgba(255, 51, 102, 0.5);">{{ errors.confirmPassword }}</div>
                </div>

                <div style="margin-bottom: 20px; position: relative;">
                    <label style="display: block; color: #00ffff; margin-bottom: 8px; font-size: 14px; font-weight: 500; text-transform: uppercase; letter-spacing: 1px; text-shadow: 0 0 5px rgba(0, 255, 255, 0.5);">验证码</label>
                    <div style="display: flex; gap: 10px; align-items: center;">
                        <input v-model="form.captcha" type="text" maxlength="4" :style="{ flex: 1, padding: '12px 16px', background: 'rgba(0, 20, 40, 0.8)', border: '1px solid rgba(0, 255, 255, 0.3)', borderRadius: '8px', fontSize: '16px', transition: 'all 0.3s ease', color: '#ffffff' }" placeholder="请输入验证码" />
                        <canvas ref="captchaCanvas" width="100" height="42" @click="generateCaptcha" :style="{ cursor: 'pointer', borderRadius: '8px', border: '1px solid rgba(0, 255, 255, 0.3)', transition: 'all 0.3s ease' }" title="点击刷新验证码"></canvas>
                    </div>
                    <div v-if="errors.captcha" style="color: #ff3366; font-size: 12px; margin-top: 5px; text-shadow: 0 0 5px rgba(255, 51, 102, 0.5);">{{ errors.captcha }}</div>
                </div>

                <button type="submit" :disabled="loading" :style="{ width: '100%', padding: '14px', background: 'linear-gradient(135deg, #00ffff 0%, #0080ff 100%)', color: '#0a0a1a', border: 'none', borderRadius: '8px', fontSize: '16px', fontWeight: 600, cursor: loading ? 'not-allowed' : 'pointer', transition: 'all 0.3s ease', textTransform: 'uppercase', letterSpacing: '2px', position: 'relative', overflow: 'hidden', opacity: loading ? 0.6 : 1 }">
                    {{ loading ? '注册中...' : '注册' }}
                </button>
            </form>

            <div style="text-align: center; margin-top: 20px; color: rgba(0, 255, 255, 0.6); font-size: 14px;">
                已有账号？<router-link to="/login" :style="{ color: '#00ffff', textDecoration: 'none', fontWeight: 500, textShadow: '0 0 5px rgba(0, 255, 255, 0.5)', transition: 'all 0.3s ease' }">立即登录</router-link>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const form = ref({
    username: '',
    phone: '',
    email: '',
    password: '',
    confirmPassword: '',
    captcha: ''
})
const errors = ref({})
const captchaCode = ref('')
const message = ref(null)
const loading = ref(false)
const captchaCanvas = ref(null)

function generateCaptcha() {
    nextTick(() => {
        const canvas = captchaCanvas.value
        if (!canvas) return
        const ctx = canvas.getContext('2d')
        const width = canvas.width
        const height = canvas.height

        // 清空画布 - 深色背景
        ctx.fillStyle = 'rgba(10, 20, 40, 0.9)'
        ctx.fillRect(0, 0, width, height)

        // 生成4位随机验证码
        const chars = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
        let code = ''

        for (let i = 0; i < 4; i++) {
            const char = chars[Math.floor(Math.random() * chars.length)]
            code += char

            ctx.save()
            // 随机位置
            const x = 15 + i * 22
            const y = 28
            // 随机旋转角度
            const angle = (Math.random() - 0.5) * 0.4
            ctx.translate(x, y)
            ctx.rotate(angle)

            // 绘制字符 - 青色霓虹效果
            ctx.font = 'bold 20px Arial'
            ctx.fillStyle = '#00ffff'
            ctx.textBaseline = 'middle'
            ctx.fillText(char, 0, 0)

            ctx.restore()
        }

        // 添加干扰线 - 青色
        for (let i = 0; i < 4; i++) {
            ctx.beginPath()
            ctx.strokeStyle = 'rgba(0, 255, 255, 0.3)'
            ctx.moveTo(Math.random() * width, Math.random() * height)
            ctx.lineTo(Math.random() * width, Math.random() * height)
            ctx.stroke()
        }

        // 添加干扰点 - 青色
        for (let i = 0; i < 30; i++) {
            ctx.beginPath()
            ctx.fillStyle = 'rgba(0, 255, 255, 0.4)'
            ctx.arc(Math.random() * width, Math.random() * height, Math.random() * 2, 0, Math.PI * 2)
            ctx.fill()
        }

        captchaCode.value = code
    })
}

function randomColor(min, max) {
    const r = Math.floor(Math.random() * (max - min) + min)
    const g = Math.floor(Math.random() * (max - min) + min)
    const b = Math.floor(Math.random() * (max - min) + min)
    return `rgb(${r},${g},${b})`
}

// 生成粒子背景
function generateParticles() {
    const particlesContainer = document.getElementById('particles-register')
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

async function handleRegister() {
    if (!validate()) return

    loading.value = true
    message.value = null

    const result = await authStore.register({
        username: form.value.username,
        phone: form.value.phone,
        email: form.value.email,
        password: form.value.password
    })

    if (result.success) {
        message.value = { type: 'success', text: '注册成功！即将跳转首页...' }
        setTimeout(() => {
            router.push('/')
        }, 1500)
    } else {
        message.value = { type: 'error', text: result.error || '注册失败' }
        generateCaptcha()
    }

    loading.value = false
}

function validate() {
    errors.value = {}
    let isValid = true

    if (!form.value.username) {
        errors.value.username = '请输入用户名'
        isValid = false
    } else if (form.value.username.length < 3) {
        errors.value.username = '用户名至少3位'
        isValid = false
    }

    if (!form.value.phone) {
        errors.value.phone = '请输入手机号'
        isValid = false
    } else if (!/^1[3-9]\d{9}$/.test(form.value.phone)) {
        errors.value.phone = '手机号格式不正确'
        isValid = false
    }

    if (!form.value.email) {
        errors.value.email = '请输入邮箱'
        isValid = false
    } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(form.value.email)) {
        errors.value.email = '邮箱格式不正确'
        isValid = false
    }

    if (!form.value.password) {
        errors.value.password = '请输入密码'
        isValid = false
    } else if (form.value.password.length < 6) {
        errors.value.password = '密码至少6位'
        isValid = false
    }

    if (!form.value.confirmPassword) {
        errors.value.confirmPassword = '请确认密码'
        isValid = false
    } else if (form.value.password !== form.value.confirmPassword) {
        errors.value.confirmPassword = '两次密码不一致'
        isValid = false
    }

    if (!form.value.captcha) {
        errors.value.captcha = '请输入验证码'
        isValid = false
    } else if (form.value.captcha.toLowerCase() !== captchaCode.value.toLowerCase()) {
        errors.value.captcha = '验证码错误'
        isValid = false
        generateCaptcha()
    }

    return isValid
}

onMounted(() => {
    generateParticles()
    generateCaptcha()
})
</script>

<style>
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
