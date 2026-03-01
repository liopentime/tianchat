# 快速诊断命令

## 1. 检查后端是否运行
```bash
curl http://localhost:8001/health
```

预期响应：
```json
{"status": "healthy", "app": "TianChat API", "version": "1.0.0", "redis": "connected"}
```

## 2. 检查Redis数据
```bash
redis-cli scard room:online:test
```

如果显示0，说明用户没有成功连接到WebSocket并添加到Redis

## 3. 查看浏览器控制台

按F12打开控制台，查看以下内容：

### Network标签
- 筛选WS (WebSocket)
- 查看是否有WebSocket连接
- 查看连接状态 (101 Switching Protocols = 成功)
- 查看是否有错误 (红色)

### Console标签
查找错误信息，常见的有：
- `WebSocket connection failed`
- `401 Unauthorized`
- `Failed to fetch`
- `Token is invalid`

## 4. 手动测试WebSocket连接

在浏览器Console中运行：

```javascript
// 检查Token
const token = localStorage.getItem('token')
console.log('Token:', token ? '存在' : '不存在')
console.log('Token长度:', token?.length)

// 尝试连接WebSocket
const ws = new WebSocket(`ws://localhost:8001/ws/test?token=${token}`)

ws.onopen = () => console.log('✅ WebSocket连接成功')
ws.onerror = (e) => console.error('❌ WebSocket错误:', e)
ws.onclose = (e) => console.log('🔌 WebSocket关闭:', e.code, e.reason)
ws.onmessage = (e) => console.log('📨 收到消息:', e.data)
```
