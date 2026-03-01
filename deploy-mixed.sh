#!/bin/bash
# TianChat 混合部署自动化脚本 - IP访问版本
# 前端：Nginx静态托管
# 后端：Docker容器

set -e

# 颜色输出
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
echo_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
echo_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# 检查是否为root用户
if [ "$EUID" -ne 0 ]; then
    echo_error "请使用root用户或sudo运行此脚本"
    exit 1
fi

echo_info "========================================"
echo_info "  TianChat 混合部署方案（IP访问）"
echo_info "  前端: Nginx静态托管"
echo_info "  后端: Docker容器"
echo_info "  访问: http://服务器IP"
echo_info "========================================"
echo ""

# ==================== 步骤1: 构建前端 ====================
echo_info "[1/6] 构建前端..."

if [ ! -d "frontend" ]; then
    echo_error "未找到frontend目录"
    exit 1
fi

cd frontend

# 检查Node.js
if ! command -v npm &> /dev/null; then
    echo_error "未安装Node.js/npm"
    echo_info "安装Node.js: curl -fsSL https://deb.nodesource.com/setup_lts.x | sudo -E bash - && sudo apt-get install -y nodejs"
    exit 1
fi

# 安装依赖
echo_info "安装前端依赖..."
npm install

# 构建
echo_info "构建前端生产版本..."
npm run build

if [ ! -d "dist" ]; then
    echo_error "前端构建失败，未找到dist目录"
    exit 1
fi

cd ..
echo_info "前端构建完成"

# ==================== 步骤2: 部署前端静态文件 ====================
echo_info "[2/6] 部署前端静态文件到 /var/www/tianchat..."

# 创建目录
mkdir -p /var/www/tianchat

# 备份旧版本
if [ -d "/var/www/tianchat" ] && [ "$(ls -A /var/www/tianchat)" ]; then
    echo_info "备份旧版本..."
    mkdir -p /var/www/tianchat_backup
    rm -rf /var/www/tianchat_backup/*
    mv /var/www/tianchat/* /var/www/tianchat_backup/ 2>/dev/null || true
fi

# 复制新版本
echo_info "复制前端构建产物..."
cp -r frontend/dist/* /var/www/tianchat/

# 设置权限
echo_info "设置文件权限..."
chown -R www-data:www-data /var/www/tianchat
chmod -R 755 /var/www/tianchat

echo_info "前端部署完成"

# ==================== 步骤3: 获取服务器IP ====================
echo_info "[3/6] 获取服务器IP..."

SERVER_IP=$(hostname -I | awk '{print $1}')
if [ -z "$SERVER_IP" ]; then
    SERVER_IP=$(curl -s ifconfig.me 2>/dev/null || echo "localhost")
fi

echo_info "服务器IP: $SERVER_IP"

# ==================== 步骤4: 配置Nginx ====================
echo_info "[4/6] 配置Nginx..."

# 检查Nginx是否安装
if ! command -v nginx &> /dev/null; then
    echo_info "安装Nginx..."
    apt-get update
    apt-get install -y nginx
fi

# 复制配置文件
echo_info "配置Nginx站点..."
cp docker/nginx/mixed-nginx.conf /etc/nginx/sites-available/tianchat

# 启用站点
ln -sf /etc/nginx/sites-available/tianchat /etc/nginx/sites-enabled/

# 删除默认站点（可选）
# rm -f /etc/nginx/sites-enabled/default

# 测试配置
echo_info "测试Nginx配置..."
nginx -t

if [ $? -eq 0 ]; then
    echo_info "Nginx配置测试通过"
    systemctl reload nginx
    echo_info "Nginx配置已重载"
else
    echo_error "Nginx配置测试失败"
    exit 1
fi

# ==================== 步骤5: 配置环境变量 ====================
echo_info "[5/6] 配置环境变量..."

if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        echo_info "从.env.example创建.env文件..."
        cp .env.example .env

        # 更新CORS配置为当前服务器IP
        if [ "$SERVER_IP" != "localhost" ]; then
            echo_info "更新CORS配置为服务器IP: $SERVER_IP"
            sed -i "s|CORS_ORIGINS=\[\"http://localhost\",\"http://127.0.0.1\"\]|CORS_ORIGINS=[\"http://$SERVER_IP\",\"http://localhost\"]|g" .env
            sed -i "s/SERVER_IP=192.168.1.100/SERVER_IP=$SERVER_IP/g" .env
        fi

        echo_warn "请编辑.env文件修改数据库密码等参数"
        read -p "是否现在编辑.env文件? (y/n) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            ${EDITOR:-vi} .env
        fi
    else
        echo_warn "未找到.env.example文件，使用默认配置"
    fi
fi

# ==================== 步骤6: 启动后端Docker容器 ====================
echo_info "[6/6] 启动后端Docker容器..."

if [ ! -f "docker-compose.yml" ]; then
    echo_error "未找到docker-compose.yml文件"
    exit 1
fi

# 检查Docker
if ! command -v docker &> /dev/null; then
    echo_error "未安装Docker"
    echo_info "安装Docker: curl -fsSL https://get.docker.com | bash"
    exit 1
fi

# 停止旧容器
echo_info "停止旧容器..."
docker-compose down 2>/dev/null || true

# 构建并启动
echo_info "构建并启动后端容器..."
docker-compose build --no-cache
docker-compose up -d

# 等待服务启动
echo_info "等待服务启动..."
sleep 15

# ==================== 验证部署 ====================
echo_info "验证部署..."
echo ""

# 检查容器状态
echo_info "Docker容器状态:"
docker-compose ps
echo ""

# 检查后端健康
echo_info "测试后端API..."
if curl -f http://localhost:8001/health &> /dev/null; then
    echo_info "✓ 后端API正常"
else
    echo_error "✗ 后端API异常"
    docker-compose logs backend
fi

# 检查前端
echo_info "测试前端静态文件..."
if [ -f "/var/www/tianchat/index.html" ]; then
    echo_info "✓ 前端文件存在"
else
    echo_error "✗ 前端文件缺失"
fi

echo ""
echo_info "========================================"
echo_info "        部署完成！"
echo_info "========================================"
echo ""

echo_info "访问地址:"
echo_info "  前端: http://$SERVER_IP"
echo_info "  后端API: http://$SERVER_IP/api/health"
echo_info "  API文档: http://$SERVER_IP/docs"
echo ""

echo_info "常用命令:"
echo_info "  查看后端日志: docker-compose logs -f backend"
echo_info "  重启后端: docker-compose restart backend"
echo_info "  更新前端: ./update-frontend.sh"
echo_info "  查看Nginx日志: tail -f /var/log/nginx/tianchat_access.log"
echo ""

echo_warn "安全提醒:"
echo_warn "  1. 修改.env中的所有默认密码"
echo_warn "  2. 配置防火墙开放80端口: sudo ufw allow 80/tcp"
echo_warn "  3. 生产环境建议配置HTTPS和域名"
echo ""

echo_info "========================================"
