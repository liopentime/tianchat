@echo off
REM TianChat 后端启动脚本

echo ======================================
echo   TianChat Backend Server
echo   重构版本 v1.0
echo ======================================
echo.

REM 检查Python环境
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python环境
    pause
    exit /b 1
)

REM 检查是否安装了依赖
echo [1/3] 检查依赖...
pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo [提示] 检测到缺少依赖，正在安装...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [错误] 依赖安装失败
        pause
        exit /b 1
    )
)

REM 启动服务器
echo [2/3] 启动服务器...
echo.
echo ======================================
echo   服务器地址: http://localhost:8001
echo   API文档:   http://localhost:8001/docs
echo   ReDoc文档: http://localhost:8001/redoc
echo ======================================
echo.
echo [3/3] 按 Ctrl+C 停止服务器
echo.

python main_refactored.py
