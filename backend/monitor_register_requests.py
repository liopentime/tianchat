"""
实时监控注册请求的工具
启动后会监听 /api/register 端点，打印详细的请求信息
"""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import uvicorn
import json
from datetime import datetime

# 创建监控应用
monitor_app = FastAPI(title="Register Request Monitor")

@monitor_app.post("/api/register")
async def monitor_register(request: Request):
    """拦截并记录所有注册请求"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # 获取请求体
    try:
        body = await request.body()
        body_str = body.decode('utf-8')
        body_data = json.loads(body_str)
    except Exception as e:
        body_str = str(body)
        body_data = {"error": f"Failed to parse: {e}"}

    # 打印详细的请求信息
    print("\n" + "=" * 80)
    print(f"[{now}] REGISTRATION REQUEST DETECTED")
    print("=" * 80)

    print("\n[REQUEST HEADERS]")
    for key, value in request.headers.items():
        print(f"  {key}: {value}")

    print("\n[REQUEST BODY]")
    print(f"  Raw: {body_str}")
    print(f"\n  Parsed Data:")
    print(f"    Username: '{body_data.get('username', 'N/A')}'")
    print(f"    Email: '{body_data.get('email', 'N/A')}'")
    print(f"    Phone: '{body_data.get('phone', 'N/A')}'")
    print(f"    Password Length: {len(body_data.get('password', ''))}")

    # 检查是否与test234相关
    username = body_data.get('username', '')
    if username.lower() == 'test234' or 'test234' in username.lower():
        print("\n  [!] WARNING: This is a test234 registration!")

    # 转发到实际的后端API
    import httpx
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "http://localhost:8001/api/register",
                json=body_data,
                headers=dict(request.headers),
                timeout=10.0
            )

            print("\n[BACKEND RESPONSE]")
            print(f"  Status Code: {response.status_code}")
            print(f"  Response Body: {response.text}")

            # 解析响应
            try:
                response_data = response.json()
                print(f"\n  Parsed Response:")
                print(f"    {json.dumps(response_data, indent=4, ensure_ascii=False)}")

                # 检查是否是错误响应
                if response.status_code == 400:
                    print(f"\n  [!] REGISTRATION REJECTED BY BACKEND")
                    print(f"  Reason: {response_data.get('detail', 'Unknown error')}")

            except:
                pass

            # 返回响应给前端
            return JSONResponse(
                content=response_data,
                status_code=response.status_code
            )

    except Exception as e:
        print(f"\n[ERROR] Failed to forward request: {e}")
        return JSONResponse(
            content={"detail": f"Monitor error: {str(e)}"},
            status_code=500
        )

    print("\n" + "=" * 80)

if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                     Registration Request Monitor                             ║
╠══════════════════════════════════════════════════════════════════════════════╣
║  This tool monitors all registration requests and prints detailed info       ║
║                                                                              ║
║  Instructions:                                                               ║
║  1. Stop your current backend server (Ctrl+C)                               ║
║  2. Run this monitor: python monitor_register_requests.py                   ║
║  3. In another terminal, start the real backend:                             ║
║     python main_refactored.py                                                ║
║  4. Change frontend API URL to http://localhost:8002 (this monitor)          ║
║  5. Try to register in frontend                                              ║
║  6. Watch the console for detailed request information                       ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """)

    uvicorn.run(
        monitor_app,
        host="0.0.0.0",
        port=8002,
        log_level="info"
    )
