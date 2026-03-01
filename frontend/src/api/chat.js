const API_BASE = '/api'

export async function getChatHistory(roomId, token) {
    const response = await fetch(`${API_BASE}/messages/${roomId}`, {
        headers: { 'Authorization': `Bearer ${token}` }
    })
    if (!response.ok) throw new Error('获取聊天记录失败')
    return response.json()
}

export async function sendMessage(roomId, content, token) {
    const response = await fetch(`${API_BASE}/messages`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ content, room_id: roomId })
    })
    if (!response.ok) throw new Error('发送消息失败')
    return response.json()
}
