#!/bin/bash

# TianChat 前端部署脚本
# 使用方法: ./deploy.sh [服务器用户名@服务器IP] [部署路径]

# 配置变量
SERVER_USER_IP=${1:-"root@your-server-ip"}  # 默认服务器地址，请修改
DEPLOY_PATH=${2:-"/var/www/tianchat"}        # 默认部署路径
DIST_DIR="./dist"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}==================================${NC}"
echo -e "${GREEN}  TianChat 前端部署工具${NC}"
echo -e "${GREEN}==================================${NC}"
echo ""

# 检查本地是否已有构建文件
if [ ! -d "$DIST_DIR" ]; then
    echo -e "${YELLOW}⚠ 未找到 dist 目录，开始构建...${NC}"
    echo -e "${YELLOW}运行: npm run build${NC}"

    # 安装依赖（如果需要）
    if [ ! -d "node_modules" ]; then
        echo -e "${YELLOW}安装依赖...${NC}"
        npm install
    fi

    # 构建项目
    npm run build

    if [ $? -ne 0 ]; then
        echo -e "${RED}✗ 构建失败！${NC}"
        exit 1
    fi

    echo -e "${GREEN}✓ 构建完成！${NC}"
else
    echo -e "${GREEN}✓ 发现已构建的 dist 目录${NC}"
fi

echo ""
echo -e "${YELLOW}部署信息:${NC}"
echo "  服务器: $SERVER_USER_IP"
echo "  部署路径: $DEPLOY_PATH"
echo ""

# 确认部署
read -p "是否继续部署？(y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${RED}✗ 部署已取消${NC}"
    exit 1
fi

# 在服务器上创建目录
echo -e "${YELLOW}在服务器上创建目录...${NC}"
ssh $SERVER_USER_IP "mkdir -p $DEPLOY_PATH"

# 上传文件到服务器
echo -e "${YELLOW}上传文件到服务器...${NC}"
rsync -avz --delete \
    $DIST_DIR/ \
    $SERVER_USER_IP:$DEPLOY_PATH/dist/

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ 文件上传成功！${NC}"

    # 询问是否重启 Nginx
    echo ""
    read -p "是否重启 Nginx？(y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo -e "${YELLOW}重启 Nginx...${NC}"
        ssh $SERVER_USER_IP "nginx -t && systemctl reload nginx"
        echo -e "${GREEN}✓ Nginx 已重启！${NC}"
    fi

    echo ""
    echo -e "${GREEN}==================================${NC}"
    echo -e "${GREEN}  部署完成！${NC}"
    echo -e "${GREEN}==================================${NC}"
    echo ""
    echo -e "${YELLOW}下一步操作:${NC}"
    echo "1. 在服务器上配置 Nginx: sudo cp nginx.conf /etc/nginx/sites-available/tianchat"
    echo "2. 启用站点: sudo ln -s /etc/nginx/sites-available/tianchat /etc/nginx/sites-enabled/"
    echo "3. 测试配置: sudo nginx -t"
    echo "4. 重启 Nginx: sudo systemctl reload nginx"
    echo ""
else
    echo -e "${RED}✗ 文件上传失败！${NC}"
    exit 1
fi
