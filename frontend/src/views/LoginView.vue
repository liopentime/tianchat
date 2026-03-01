<template>
    <div style="font-family: 'Orbitron', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #0a0a1a; height: 100vh; display: flex; align-items: center; justify-content: center; overflow: hidden; position: relative;">
        <!-- 粒子背景 -->
        <div id="particles" style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; z-index: 0; pointer-events: none;"></div>

        <!-- 扫描线效果 -->
        <div style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; background: repeating-linear-gradient(0deg, rgba(0, 255, 255, 0.03) 0px, rgba(0, 255, 255, 0.03) 1px, transparent 1px, transparent 2px); z-index: 1; pointer-events: none;"></div>

        <!-- 网格背景 -->
        <div style="position: fixed; top: 0; left: 0; width: 100%; height: 100%; background-image: linear-gradient(rgba(0, 255, 255, 0.1) 1px, transparent 1px), linear-gradient(90deg, rgba(0, 255, 255, 0.1) 1px, transparent 1px); background-size: 50px 50px; z-index: 0; animation: gridMove 20s linear infinite;"></div>

        <div style="background: rgba(10, 20, 40, 0.85); padding: 40px; border-radius: 12px; box-shadow: 0 0 20px rgba(0, 255, 255, 0.3), 0 0 40px rgba(0, 255, 255, 0.2), inset 0 0 20px rgba(0, 255, 255, 0.1); width: 100%; max-width: 400px; position: relative; z-index: 10; border: 1px solid rgba(0, 255, 255, 0.3); backdrop-filter: blur(10px);">
            <h1 style="text-align: center; color: #00ffff; margin-bottom: 30px; font-size: 28px; font-weight: 600; text-shadow: 0 0 10px #00ffff, 0 0 20px #00ffff; letter-spacing: 2px; position: relative;">用户登录</h1>

            <div v-if="message" :style="{ padding: '12px', borderRadius: '8px', marginBottom: '20px', textAlign: 'center', fontSize: '14px', animation: 'messageFadeIn 0.3s ease', background: message.type === 'success' ? 'rgba(0, 255, 136, 0.2)' : 'rgba(255, 51, 102, 0.2)', color: message.type === 'success' ? '#00ff88' : '#ff3366', border: `1px solid ${message.type === 'success' ? 'rgba(0, 255, 136, 0.3)' : 'rgba(255, 51, 102, 0.3)'}` }">
                {{ message.text }}
            </div>

            <!-- 登录方式切换 -->
            <div style="display: flex; margin-bottom: 25px; background: rgba(0, 20, 40, 0.6); border-radius: 8px; padding: 4px; border: 1px solid rgba(0, 255, 255, 0.2);">
                <div @click="switchLoginMode('username')" :style="{ flex: 1, padding: '10px 20px', textAlign: 'center', cursor: 'pointer', color: loginMode === 'username' ? '#00ffff' : 'rgba(0, 255, 255, 0.6)', fontSize: '14px', fontWeight: '500', transition: 'all 0.3s ease', borderRadius: '6px', textTransform: 'uppercase', letterSpacing: '1px', background: loginMode === 'username' ? 'linear-gradient(135deg, rgba(0, 255, 255, 0.3) 0%, rgba(0, 128, 255, 0.3) 100%)' : 'transparent', border: loginMode === 'username' ? '1px solid rgba(0, 255, 255, 0.4)' : 'none' }">
                    用户名登录
                </div>
                <div @click="switchLoginMode('phone')" :style="{ flex: 1, padding: '10px 20px', textAlign: 'center', cursor: 'pointer', color: loginMode === 'phone' ? '#00ffff' : 'rgba(0, 255, 255, 0.6)', fontSize: '14px', fontWeight: '500', transition: 'all 0.3s ease', borderRadius: '6px', textTransform: 'uppercase', letterSpacing: '1px', background: loginMode === 'phone' ? 'linear-gradient(135deg, rgba(0, 255, 255, 0.3) 0%, rgba(0, 128, 255, 0.3) 100%)' : 'transparent', border: loginMode === 'phone' ? '1px solid rgba(0, 255, 255, 0.4)' : 'none' }">
                    手机号登录
                </div>
            </div>

            <!-- 用户名登录表单 -->
            <form v-if="loginMode === 'username'" @submit.prevent="handleLogin">
                <div style="margin-bottom: 20px; position: relative;">
                    <label style="display: block; color: #00ffff; margin-bottom: 8px; font-size: 14px; font-weight: 500; text-transform: uppercase; letter-spacing: 1px; text-shadow: 0 0 5px rgba(0, 255, 255, 0.5);">用户名</label>
                    <input v-model="form.username" type="text" :style="{ width: '100%', padding: '12px 16px', background: 'rgba(0, 20, 40, 0.8)', border: '1px solid rgba(0, 255, 255, 0.3)', borderRadius: '8px', fontSize: '16px', transition: 'all 0.3s ease', color: '#ffffff' }" placeholder="请输入用户名" />
                    <div v-if="errors.username" style="color: #ff3366; font-size: 12px; margin-top: 5px; text-shadow: 0 0 5px rgba(255, 51, 102, 0.5);">{{ errors.username }}</div>
                </div>

                <div style="margin-bottom: 20px; position: relative;">
                    <label style="display: block; color: #00ffff; margin-bottom: 8px; font-size: 14px; font-weight: 500; text-transform: uppercase; letter-spacing: 1px; text-shadow: 0 0 5px rgba(0, 255, 255, 0.5);">密码</label>
                    <input v-model="form.password" type="password" :style="{ width: '100%', padding: '12px 16px', background: 'rgba(0, 20, 40, 0.8)', border: '1px solid rgba(0, 255, 255, 0.3)', borderRadius: '8px', fontSize: '16px', transition: 'all 0.3s ease', color: '#ffffff' }" placeholder="请输入密码" />
                    <div v-if="errors.password" style="color: #ff3366; font-size: 12px; margin-top: 5px; text-shadow: 0 0 5px rgba(255, 51, 102, 0.5);">{{ errors.password }}</div>
                </div>

                <button type="submit" :disabled="loading" :style="{ width: '100%', padding: '14px', background: 'linear-gradient(135deg, #00ffff 0%, #0080ff 100%)', color: '#0a0a1a', border: 'none', borderRadius: '8px', fontSize: '16px', fontWeight: '600', cursor: loading ? 'not-allowed' : 'pointer', transition: 'all 0.3s ease', textTransform: 'uppercase', letterSpacing: '2px', position: 'relative', overflow: 'hidden', opacity: loading ? 0.6 : 1 }">
                    {{ loading ? '登录中...' : '登录' }}
                </button>
            </form>

            <!-- 手机号登录表单 -->
            <form v-else @submit.prevent="handleLoginPhone">
                <div style="margin-bottom: 20px; position: relative;">
                    <label style="display: block; color: #00ffff; margin-bottom: 8px; font-size: 14px; font-weight: 500; text-transform: uppercase; letter-spacing: 1px; text-shadow: 0 0 5px rgba(0, 255, 255, 0.5);">手机号</label>
                    <input v-model="phoneForm.phone" type="text" maxlength="11" :style="{ width: '100%', padding: '12px 16px', background: 'rgba(0, 20, 40, 0.8)', border: '1px solid rgba(0, 255, 255, 0.3)', borderRadius: '8px', fontSize: '16px', transition: 'all 0.3s ease', color: '#ffffff' }" placeholder="请输入手机号" />
                    <div v-if="errors.phone" style="color: #ff3366; font-size: 12px; margin-top: 5px; text-shadow: 0 0 5px rgba(255, 51, 102, 0.5);">{{ errors.phone }}</div>
                </div>

                <div style="margin-bottom: 20px; position: relative;">
                    <label style="display: block; color: #00ffff; margin-bottom: 8px; font-size: 14px; font-weight: 500; text-transform: uppercase; letter-spacing: 1px; text-shadow: 0 0 5px rgba(0, 255, 255, 0.5);">短信验证码</label>
                    <div style="display: flex; gap: 10px;">
                        <input v-model="phoneForm.code" type="text" maxlength="6" :style="{ flex: 1, padding: '12px 16px', background: 'rgba(0, 20, 40, 0.8)', border: '1px solid rgba(0, 255, 255, 0.3)', borderRadius: '8px', fontSize: '16px', transition: 'all 0.3s ease', color: '#ffffff' }" placeholder="请输入验证码" />
                        <button type="button" @click="sendSmsCode" :disabled="countdown > 0 || loading" :style="{ padding: '0 16px', background: 'linear-gradient(135deg, rgba(0, 255, 255, 0.2) 0%, rgba(0, 128, 255, 0.2) 100%)', color: '#00ffff', border: '1px solid rgba(0, 255, 255, 0.4)', borderRadius: '8px', fontSize: '13px', cursor: countdown > 0 || loading ? 'not-allowed' : 'pointer', transition: 'all 0.3s ease', whiteSpace: 'nowrap', textTransform: 'uppercase', letterSpacing: '1px', fontWeight: '500', opacity: countdown > 0 || loading ? 0.5 : 1 }">
                            {{ countdown > 0 ? `${countdown}秒` : '获取验证码' }}
                        </button>
                    </div>
                    <div v-if="errors.code" style="color: #ff3366; font-size: 12px; margin-top: 5px; text-shadow: 0 0 5px rgba(255, 51, 102, 0.5);">{{ errors.code }}</div>
                </div>

                <div style="margin-bottom: 20px; position: relative;">
                    <label style="display: block; color: #00ffff; margin-bottom: 8px; font-size: 14px; font-weight: 500; text-transform: uppercase; letter-spacing: 1px; text-shadow: 0 0 5px rgba(0, 255, 255, 0.5);">图形验证码</label>
                    <div style="display: flex; gap: 10px; align-items: center;">
                        <input v-model="phoneForm.captcha" type="text" maxlength="4" :style="{ flex: 1, padding: '12px 16px', background: 'rgba(0, 20, 40, 0.8)', border: '1px solid rgba(0, 255, 255, 0.3)', borderRadius: '8px', fontSize: '16px', transition: 'all 0.3s ease', color: '#ffffff' }" placeholder="请输入验证码" />
                        <canvas ref="captchaCanvas" width="100" height="40" @click="generateCaptcha" :style="{ border: '1px solid rgba(0, 255, 255, 0.3)', borderRadius: '8px', cursor: 'pointer', transition: 'all 0.3s ease' }"></canvas>
                    </div>
                    <div v-if="errors.captcha" style="color: #ff3366; font-size: 12px; margin-top: 5px; text-shadow: 0 0 5px rgba(255, 51, 102, 0.5);">{{ errors.captcha }}</div>
                </div>

                <button type="submit" :disabled="loading" :style="{ width: '100%', padding: '14px', background: 'linear-gradient(135deg, #00ffff 0%, #0080ff 100%)', color: '#0a0a1a', border: 'none', borderRadius: '8px', fontSize: '16px', fontWeight: '600', cursor: loading ? 'not-allowed' : 'pointer', transition: 'all 0.3s ease', textTransform: 'uppercase', letterSpacing: '2px', position: 'relative', overflow: 'hidden', opacity: loading ? 0.6 : 1 }">
                    {{ loading ? '登录中...' : '登录' }}
                </button>
            </form>

            <div style="text-align: center; margin-top: 20px; color: rgba(0, 255, 255, 0.6); fontSize: '14px';">
                还没有账号？<router-link to="/register" :style="{ color: '#00ffff', textDecoration: 'none', fontWeight: '500', textShadow: '0 0 5px rgba(0, 255, 255, 0.5)', transition: 'all 0.3s ease' }">立即注册</router-link>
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

const loginMode = ref('username')
const form = ref({ username: '', password: '' })
const phoneForm = ref({ phone: '', code: '', captcha: '' })
const errors = ref({})
const message = ref(null)
const loading = ref(false)
const countdown = ref(0)
const countdownTimer = ref(null)
const captchaCode = ref('')
const captchaCanvas = ref(null)

function switchLoginMode(mode) {
    loginMode.value = mode
    clearErrors()
    message.value = null
}

function clearErrors() {
    errors.value = {}
}

function generateCaptcha() {
    nextTick(() => {
        const canvas = captchaCanvas.value
        if (!canvas) return
        const ctx = canvas.getContext('2d')

        // 清空画布
        ctx.fillStyle = 'rgba(10, 20, 40, 0.9)'
        ctx.fillRect(0, 0, canvas.width, canvas.height)

        // 生成4位随机验证码
        const chars = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'
        let code = ''

        for (let i = 0; i < 4; i++) {
            const char = chars[Math.floor(Math.random() * chars.length)]
            code += char

            ctx.save()
            const x = 15 + i * 22
            const y = 28
            const angle = (Math.random() - 0.5) * 0.4
            ctx.translate(x, y)
            ctx.rotate(angle)

            ctx.font = 'bold 20px Arial'
            ctx.fillStyle = '#00ffff'
            ctx.textBaseline = 'middle'
            ctx.fillText(char, 0, 0)

            ctx.restore()
        }

        // 添加干扰线
        for (let i = 0; i < 4; i++) {
            ctx.beginPath()
            ctx.strokeStyle = 'rgba(0, 255, 255, 0.3)'
            ctx.moveTo(Math.random() * canvas.width, Math.random() * canvas.height)
            ctx.lineTo(Math.random() * canvas.width, Math.random() * canvas.height)
            ctx.stroke()
        }

        // 添加干扰点
        for (let i = 0; i < 30; i++) {
            ctx.beginPath()
            ctx.fillStyle = 'rgba(0, 255, 255, 0.4)'
            ctx.arc(Math.random() * canvas.width, Math.random() * canvas.height, Math.random() * 2, 0, Math.PI * 2)
            ctx.fill()
        }

        captchaCode.value = code
    })
}

async function handleLogin() {
    if (!validateUsernameLogin()) return

    loading.value = true
    message.value = null

    const result = await authStore.login(form.value)

    if (result.success) {
        message.value = { type: 'success', text: '登录成功！' }
        setTimeout(() => {
            router.push('/')
        }, 1000)
    } else {
        message.value = { type: 'error', text: result.error || '登录失败' }
    }

    loading.value = false
}

async function handleLoginPhone() {
    if (!validatePhoneForm()) return

    loading.value = true
    message.value = null

    try {
        const response = await fetch('/api/login-phone', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                phone: phoneForm.value.phone,
                code: phoneForm.value.code
            })
        })

        const data = await response.json()

        if (response.ok) {
            message.value = { type: 'success', text: '登录成功！' }

            // 更新 authStore 状态
            authStore.token = data.access_token
            localStorage.setItem('token', data.access_token)

            // 获取用户信息
            await authStore.fetchUser()

            setTimeout(() => {
                router.push('/')
            }, 1000)
        } else {
            message.value = { type: 'error', text: data.detail || '登录失败' }
        }
    } catch (error) {
        message.value = { type: 'error', text: '网络错误，请稍后重试' }
    } finally {
        loading.value = false
    }
}

async function sendSmsCode() {
    if (!phoneForm.value.phone) {
        errors.value = { phone: '请输入手机号' }
        return
    }
    if (!/^1[3-9]\d{9}$/.test(phoneForm.value.phone)) {
        errors.value = { phone: '手机号格式不正确' }
        return
    }
    if (!phoneForm.value.captcha) {
        errors.value = { captcha: '请输入图形验证码' }
        return
    }
    if (phoneForm.value.captcha.toUpperCase() !== captchaCode.value) {
        errors.value = { captcha: '图形验证码错误' }
        generateCaptcha()
        return
    }

    loading.value = true
    message.value = null

    try {
        const response = await fetch('/api/send-sms-code', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                phone: phoneForm.value.phone,
                captcha: phoneForm.value.captcha
            })
        })

        const data = await response.json()

        if (response.ok) {
            message.value = { type: 'success', text: '验证码已发送' }
            countdown.value = 60
            countdownTimer.value = setInterval(() => {
                countdown.value--
                if (countdown.value <= 0) {
                    clearInterval(countdownTimer.value)
                    countdownTimer.value = null
                }
            }, 1000)
        } else {
            message.value = { type: 'error', text: data.detail || '发送失败' }
        }
    } catch (error) {
        message.value = { type: 'error', text: '网络错误，请稍后重试' }
    } finally {
        loading.value = false
    }
}

function validateUsernameLogin() {
    errors.value = {}
    let isValid = true

    if (!form.value.username) {
        errors.value.username = '请输入用户名'
        isValid = false
    }

    if (!form.value.password) {
        errors.value.password = '请输入密码'
        isValid = false
    } else if (form.value.password.length < 6) {
        errors.value.password = '密码至少6位'
        isValid = false
    }

    return isValid
}

function validatePhoneForm() {
    errors.value = {}
    let isValid = true

    if (!phoneForm.value.phone) {
        errors.value.phone = '请输入手机号'
        isValid = false
    } else if (!/^1[3-9]\d{9}$/.test(phoneForm.value.phone)) {
        errors.value.phone = '手机号格式不正确'
        isValid = false
    }

    if (!phoneForm.value.code) {
        errors.value.code = '请输入验证码'
        isValid = false
    } else if (!/^\d{6}$/.test(phoneForm.value.code)) {
        errors.value.code = '验证码格式不正确'
        isValid = false
    }

    if (!phoneForm.value.captcha) {
        errors.value.captcha = '请输入图形验证码'
        isValid = false
    } else if (phoneForm.value.captcha.toUpperCase() !== captchaCode.value) {
        errors.value.captcha = '验证码错误'
        generateCaptcha()
        isValid = false
    }

    return isValid
}

// 生成粒子背景
function generateParticles() {
    const particlesContainer = document.getElementById('particles')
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
