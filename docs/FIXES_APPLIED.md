# 已应用的修复

## 修复1: WebSocket连接问题

### 修复内容
将WebSocket的token从路径参数改为查询参数

### 修改文件
- `backend/main_refactored.py`
- `backend/api/websocket.py`

### 修改详情

#### main_refactored.py
```python
# 修改前
@app.websocket("/ws/{room_id}/{token}")
async def websocket_endpoint(websocket, room_id: str, token: str):

# 修改后
@app.websocket("/ws/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str, token: str = Query(None)):
```

#### api/websocket.py
```python
# 在websocket_handler函数开头添加token验证
async def websocket_handler(websocket: WebSocket, room_id: str, token: str):
    # 添加token检查
    if not token:
        print("[WebSocket] Token为空，拒绝连接")
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    print(f"[WebSocket] 收到连接请求: room_id={room_id}, token={token[:20] if len(token) > 20 else token}...")
```

### 测试结果
待测试验证

---

## 修复时间
2026-02-26
