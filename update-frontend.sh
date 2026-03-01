#!/bin/bash
# TianChat 前端快速更新脚本

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
echo_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }

echo_info "=== 更新前端 ==="
echo ""

# 1. 拉取最新代码
echo_info "[1/4] 拉取最新代码..."
git pull

# 2. 安装依赖
echo_info "[2/4] 安装依赖..."
cd frontend
npm install

# 3. 构建
echo_info "[3/4] 构建前端..."
npm run build

# 4. 部署
echo_info "[4/4] 部署到服务器..."
cd ..
sudo cp -r frontend/dist/* /var/www/tianchat/
sudo chown -R www-data:www-data /var/www/tianchat

echo ""
echo_info "=== 前端更新完成 ==="
echo_info "访问: http://$(curl -s ifconfig.me)"
