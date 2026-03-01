const API_BASE = '/api'

async function handleResponse(response) {
    if (!response.ok) {
        const error = await response.json().catch(() => ({ error: '请求失败' }))
        throw new Error(error.error || error.detail || '请求失败')
    }
    return response.json()
}

function getAuthHeaders(token) {
    return {
        'Content-Type': 'application/json',
        ...(token && { 'Authorization': `Bearer ${token}` })
    }
}

export async function login({ username, password }) {
    const response = await fetch(`${API_BASE}/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
    })
    return handleResponse(response)
}

export async function register({ username, email, password, phone }) {
    const response = await fetch(`${API_BASE}/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, email, password, phone })
    })
    return handleResponse(response)
}

export async function fetchUser(token) {
    const response = await fetch(`${API_BASE}/me`, {
        headers: { 'Authorization': `Bearer ${token}` }
    })
    return handleResponse(response)
}
