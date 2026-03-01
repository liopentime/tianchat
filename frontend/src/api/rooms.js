const API_BASE = '/api'

export async function getRooms(token) {
    const response = await fetch(`${API_BASE}/rooms`, {
        headers: { 'Authorization': `Bearer ${token}` }
    })
    if (!response.ok) throw new Error('获取房间列表失败')
    return response.json()
}

export async function getCategorizedRooms(token, page = 1, pageSize = 20, category = null, search = null) {
    const params = new URLSearchParams({
        page: page.toString(),
        page_size: pageSize.toString()
    })

    if (category) params.append('category', category)
    if (search) params.append('search', search)

    const response = await fetch(`${API_BASE}/rooms/categorized?${params}`, {
        headers: { 'Authorization': `Bearer ${token}` }
    })
    if (!response.ok) throw new Error('获取分类房间列表失败')
    return response.json()
}

export async function createRoom(name, description, category = 'general', isPublic = true, token) {
    const response = await fetch(`${API_BASE}/rooms`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ name, description, category, is_public: isPublic })
    })
    if (!response.ok) throw new Error('创建房间失败')
    return response.json()
}

export async function joinRoom(roomId, token) {
    const response = await fetch(`${API_BASE}/rooms/${roomId}/join`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` }
    })
    if (!response.ok) throw new Error('加入房间失败')
    return response.json()
}
