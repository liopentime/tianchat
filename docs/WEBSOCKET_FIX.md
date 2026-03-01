# WebSocket 403 错误问题分析与修复方案

## 问题描述

WebSocket连接时返回 `403 Forbidden` 错误，导致无法建立实时连接。

### 错误详情
```
Handshake status 403 Forbidden
```

## 问题分析

### 1. Token验证流程

WebSocket连接的验证流程：
```
WebSocket连接请求
  ↓
提取token参数
  ↓
调用 verify_ws_token(token)
  ↓
验证失败 → 返回403
验证成功 → 建立连接
```

### 2. 代码分析

**`api/websocket.py`** (第15-21行):
```python
async def websocket_handler(websocket: WebSocket, room_id: str, token: str):
    """WebSocket连接处理器"""
    # 验证JWT token
    user = await verify_ws_token(token)
    if not user:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return
```

**`core/security.py`** (第101-109行):
```python
async def verify_ws_token(token: str) -> Optional[Dict]:
    """WebSocket token验证"""
    from services.user_service import get_user_by_username

    username = verify_token(token)
    if not username:
        return None

    return get_user_by_username(username)
```

### 3. 可能的原因

#### 原因A: Token格式问题
测试脚本可能传递了错误的token格式

#### 原因B: Token过期
JWT token可能已经过期

#### 原因C: 用户不存在
Token中的username在数据库中不存在

#### 原因D: 异步函数调用问题
虽然`verify_ws_token`是async函数，但测试可能无法正确处理

### 4. 根本原因

**最可能的原因**：WebSocket连接在握手阶段失败，在`websocket_handler`函数被调用之前就已经返回403了。

检查FastAPI WebSocket的实现，FastAPI会在路径参数验证失败时自动返回403。

## 解决方案

### 方案1: 添加调试日志（推荐先尝试）

修改 `api/websocket.py`，添加详细的日志输出：

```python
async def websocket_handler(websocket: WebSocket, room_id: str, token: str):
    """WebSocket连接处理器"""
    # 添加调试日志
    print(f"[WebSocket] 收到连接请求")
    print(f"[WebSocket] room_id: {room_id}")
    print(f"[WebSocket] token前20字符: {token[:20] if token else 'None'}")

    # 验证JWT token
    try:
        user = await verify_ws_token(token)
        print(f"[WebSocket] Token验证结果: {'成功' if user else '失败'}")
        if user:
            print(f"[WebSocket] 用户: {user.get('username')}")
    except Exception as e:
        print(f"[WebSocket] Token验证异常: {e}")
        await websocket.close(code=status.WS_1011_SERVER_ERROR)
        return

    if not user:
        print(f"[WebSocket] 验证失败，关闭连接")
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    # ... 其余代码
```

### 方案2: 修改WebSocket端点定义

**当前实现** (`main_refactored.py`):
```python
@app.websocket("/ws/{room_id}/{token}")
async def websocket_endpoint(websocket, room_id: str, token: str):
    """WebSocket连接端点"""
    await websocket_handler(websocket, room_id, token)
```

**问题**：FastAPI的WebSocket端点在路径参数提取阶段可能已经验证失败。

**修复方案1**：使用查询参数而不是路径参数
```python
@app.websocket("/ws/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str, token: str):
    """WebSocket连接端点 - 使用查询参数"""
    await websocket_handler(websocket, room_id, token)
```

客户端连接时：
```python
ws_url = f"{WS_URL}/ws/{room_id}?token={token}"
```

**修复方案2**：在路径参数中处理token缺失
```python
@app.websocket("/ws/{room_id}/{token}")
async def websocket_endpoint(websocket: WebSocket, room_id: str, token: str = None):
    """WebSocket连接端点"""
    if not token:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    await websocket_handler(websocket, room_id, token)
```

### 方案3: 检查测试脚本的Token获取

检查测试脚本 `test_api_functionality.py` 中token的获取和使用：

```python
# 当前代码 (第427-433行)
def test_websocket_connection(token: str, room_id: str) -> bool:
    """测试WebSocket连接"""
    try:
        ws_url = f"{WS_URL}/ws/{room_id}/{token}"
        ws = websocket.create_connection(ws_url, timeout=5)
```

**问题**：可能token为None或格式错误。

**修复**：添加token验证
```python
def test_websocket_connection(token: str, room_id: str) -> bool:
    """测试WebSocket连接"""
    try:
        if not token:
            print("[ERROR] Token为空，无法进行WebSocket测试")
            return False

        print(f"[DEBUG] 使用token连接WebSocket: {token[:20]}...")
        ws_url = f"{WS_URL}/ws/{room_id}/{token}"
        ws = websocket.create_connection(ws_url, timeout=5)
```

### 方案4: 使用子协议认证（最佳实践）

```python
@app.websocket("/ws/{room_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    room_id: str,
    token: str = Query(None)
):
    """WebSocket连接端点 - 使用查询参数传递token"""
    if not token:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    await websocket.accept()

    user = await verify_ws_token(token)
    if not user:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    # 连接到房间
    await manager.connect(room_id, websocket, user["id"], user["username"])
    # ...
```

客户端连接：
```python
ws_url = f"{WS_URL}/ws/{room_id}?token={token}"
```

## 推荐的修复步骤

### 步骤1: 添加调试日志
在 `api/websocket.py` 中添加详细的日志输出，运行测试并查看控制台输出。

### 步骤2: 验证Token获取
在测试脚本中添加token验证，确保token不为None。

### 步骤3: 尝试查询参数方案
将token从路径参数改为查询参数。

### 步骤4: 测试验证
运行修复后的测试，验证WebSocket连接是否正常。

## 修复后的测试方法

### 方法1: 手动测试
使用Postman或简单的Python脚本测试：

```python
import asyncio
import websockets
import requests

# 1. 先登录获取token
response = requests.post(
    "http://localhost:8001/api/login",
    json={"username": "testuser1", "password": "password123"}
)
token = response.json()["access_token"]

# 2. 连接WebSocket
async def test_ws():
    uri = f"ws://localhost:8001/ws/general?token={token}"
    async with websockets.connect(uri) as websocket:
        print("WebSocket连接成功!")
        greeting = await websocket.recv()
        print(f"收到消息: {greeting}")

asyncio.run(test_ws())
```

### 方法2: 浏览器测试
在浏览器控制台中：

```javascript
// 1. 先登录获取token
const loginResponse = await fetch('http://localhost:8001/api/login', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({username: 'testuser1', password: 'password123'})
});
const {access_token} = await loginResponse.json();

// 2. 连接WebSocket
const ws = new WebSocket(`ws://localhost:8001/ws/general?token=${access_token}`);
ws.onopen = () => console.log('WebSocket连接成功');
ws.onmessage = (event) => console.log('收到消息:', event.data);
ws.onerror = (error) => console.error('WebSocket错误:', error);
```

## 预期结果

修复后，WebSocket测试应该：
1. 成功建立连接
2. 接收到用户加入消息
3. 能够发送和接收实时消息

## 后续优化建议

1. **添加WebSocket心跳机制**
   - 定期发送ping/pong消息
   - 检测并清理死连接

2. **实现重连机制**
   - 自动重连
   - 指数退避策略

3. **添加连接日志**
   - 记录连接、断开时间
   - 统计在线用户数

4. **性能优化**
   - 使用消息队列广播
   - 限制单房间最大连接数

---

**文档创建时间**: 2026-02-26
**问题状态**: 待修复
**优先级**: 高
