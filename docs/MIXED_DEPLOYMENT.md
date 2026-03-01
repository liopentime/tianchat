# 混合部署方案：Nginx静态前端 + Docker后端

## 方案对比

### 方案A：全Docker部署（之前提供的）
```
Docker Frontend (Vue3) → Nginx容器
Docker Backend (FastAPI)
Docker MySQL
Docker Redis
```
**优点**：一键部署、环境统一
**缺点**：前端构建慢、更新前端需重建镜像

### 方案B：混合部署（推荐）⭐
```
Nginx直接托管前端静态文件（构建产物）
Docker Backend (FastAPI)
Docker MySQL
Docker Redis
```
**优点**：
- ✅ 前端部署简单快捷
- ✅ 后端独立扩展
- ✅ 前端可使用CDN
- ✅ 更新前端无需重启Docker
- ✅ 调试更方便
- ✅ 减少Docker镜像大小

**缺点**：
- 需要手动构建前端（但很简单）

---

## 架构图

```
                    ┌─────────────────────────────────┐
                    │         用户浏览器               │
                    └──────────────┬──────────────────┘
                                   │
                    ┌──────────────┴──────────────────┐
                    │                                 │
                    ▼                                 ▼
            ┌───────────────┐               ┌───────────────┐
            │  前端静态文件   │               │   API请求     │
            │  (Nginx托管)   │               │   /api/*      │
            │   /var/www/   │               │   /ws/*       │
            └───────────────┘               └───────┬───────┘
                                                    │
                    ┌───────────────────────────────┴───────┐
                    │           Nginx 反向代理              │
                    │        (Docker容器内部)               │
                    └───────────────────┬───────────────────┘
                                        │
                    ┌───────────────────┴───────────────────┐
                    │                                       │
                    ▼                                       ▼
            ┌───────────────┐                     ┌───────────────┐
            │   Backend     │                     │    MySQL      │
            │  (FastAPI)    │────────────────────▶│   :3306       │
            │   :8001       │                     │               │
            └───────┬───────┘                     └───────────────┘
                    │
                    ▼
            ┌───────────────┐
            │    Redis      │
            │    :6379      │
            └───────────────┘

前端：Nginx直接托管 /var/www/tianchat 中的静态文件
后端：Docker容器运行
数据库：Docker容器运行（内部网络）
```

---

## 快速开始

### 步骤1: 构建前端

```bash
cd frontend

# 安装依赖
npm install

# 构建生产版本
npm run build

# 构建产物在 dist/ 目录
```

### 步骤2: 部署前端到服务器

```bash
# 创建网站目录
sudo mkdir -p /var/www/tianchat

# 复制构建产物
sudo cp -r frontend/dist/* /var/www/tianchat/

# 设置权限
sudo chown -R www-data:www-data /var/www/tianchat
sudo chmod -R 755 /var/www/tianchat
```

### 步骤3: 配置Nginx

```bash
# 复制Nginx配置
sudo cp docker/nginx/mixed-nginx.conf /etc/nginx/sites-available/tianchat

# 创建软链接启用站点
sudo ln -s /etc/nginx/sites-available/tianchat /etc/nginx/sites-enabled/

# 测试配置
sudo nginx -t

# 重载Nginx
sudo systemctl reload nginx
```

### 步骤4: 启动后端Docker容器

```bash
# 使用仅后端的编排文件
docker-compose -f docker-compose-backend-only.yml up -d
```

### 步骤5: 访问测试

```bash
# 前端
http://yourdomain.com

# 后端API
http://yourdomain.com/api/health

# API文档
http://yourdomain.com/api/docs
```

---

## 配置文件详解

### 1. Nginx配置（服务器上）

文件：`/etc/nginx/sites-available/tianchat`

```nginx
# HTTP 重定向到 HTTPS
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    # Let's Encrypt验证
    location /.well-known/acme-challenge/ {
        root /var/www/certbot;
    }

    location / {
        return 301 https://$host$request_uri;
    }
}

# HTTPS 主服务
server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    # SSL证书
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    # SSL配置
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    ssl_session_cache shared:SSL:10m;

    # 安全头
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # 日志
    access_log /var/log/nginx/tianchat_access.log;
    error_log /var/log/nginx/tianchat_error.log;

    # ==================== 前端静态文件 ====================
    location / {
        root /var/www/tianchat;
        try_files $uri $uri/ /index.html;

        # 静态资源缓存
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
            access_log off;
        }
    }

    # ==================== 后端API代理 ====================
    location /api/ {
        proxy_pass http://127.0.0.1:8001/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        client_max_body_size 10M;
    }

    # ==================== WebSocket ====================
    location /ws/ {
        proxy_pass http://127.0.0.1:8001;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;

        # 长连接配置
        proxy_read_timeout 7d;
        proxy_send_timeout 7d;
    }

    # ==================== API文档（可选）====================
    location /docs {
        proxy_pass http://127.0.0.1:8001;
        proxy_set_header Host $host;
    }

    location /redoc {
        proxy_pass http://127.0.0.1:8001;
        proxy_set_header Host $host;
    }

    location /openapi.json {
        proxy_pass http://127.0.0.1:8001;
        proxy_set_header Host $host;
    }
}
```

### 2. Docker Compose配置（仅后端）

文件：`docker-compose-backend-only.yml`

```yaml
version: '3.8'

services:
  # ==================== MySQL 数据库 ====================
  mysql:
    image: mysql:8.0
    container_name: tianchat-mysql
    restart: unless-stopped
    environment:
      MYSQL_ROOT_PASSWORD: ${MYSQL_ROOT_PASSWORD:-tianchat_root_pass_2024}
      MYSQL_DATABASE: ${MYSQL_DATABASE:-tianchat}
      MYSQL_USER: ${MYSQL_USER:-tianchat}
      MYSQL_PASSWORD: ${MYSQL_PASSWORD:-tianchat_pass_2024}
      TZ: Asia/Shanghai
    volumes:
      - mysql_data:/var/lib/mysql
      - ./docker/mysql/init:/docker-entrypoint-initdb.d:ro
    command: --default-authentication-plugin=mysql_native_password --character-set-server=utf8mb4 --collation-server=utf8mb4_unicode_ci
    healthcheck:
      test: ["CMD", "mysqladmin", "ping", "-h", "localhost", "-u", "root", "-p${MYSQL_ROOT_PASSWORD:-tianchat_root_pass_2024}"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - tianchat-network

  # ==================== Redis 缓存 ====================
  redis:
    image: redis:7-alpine
    container_name: tianchat-redis
    restart: unless-stopped
    volumes:
      - redis_data:/data
    command: redis-server --appendonly yes --requirepass ${REDIS_PASSWORD:-redis_pass_2024}
    healthcheck:
      test: ["CMD", "redis-cli", "--raw", "incr", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - tianchat-network

  # ==================== 后端服务 ====================
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    container_name: tianchat-backend
    restart: unless-stopped
    ports:
      - "8001:8001"  # 暴露到主机，供Nginx代理
    environment:
      SECRET_KEY: ${SECRET_KEY}
      MYSQL_HOST: mysql
      MYSQL_PORT: 3306
      MYSQL_USER: ${MYSQL_USER:-tianchat}
      MYSQL_PASSWORD: ${MYSQL_PASSWORD:-tianchat_pass_2024}
      MYSQL_DATABASE: ${MYSQL_DATABASE:-tianchat}
      REDIS_HOST: redis
      REDIS_PORT: 6379
      REDIS_PASSWORD: ${REDIS_PASSWORD:-redis_pass_2024}
      REDIS_DB: 0
      CORS_ORIGINS: ${CORS_ORIGINS:-["https://yourdomain.com","https://www.yourdomain.com"]}
      ACCESS_TOKEN_EXPIRE_MINUTES: ${ACCESS_TOKEN_EXPIRE_MINUTES:-30}
    volumes:
      - backend_logs:/app/logs
    depends_on:
      mysql:
        condition: service_healthy
      redis:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8001/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 10s
    networks:
      - tianchat-network

volumes:
  mysql_data:
    driver: local
  redis_data:
    driver: local
  backend_logs:
    driver: local

networks:
  tianchat-network:
    driver: bridge
```

---

## 部署脚本

### 自动部署脚本

文件：`deploy-mixed.sh`

```bash
#!/bin/bash
set -e

GREEN='\033[0;32m'
NC='\033[0m'

echo -e "${GREEN}=== TianChat 混合部署脚本 ===${NC}"

# 1. 构建前端
echo -e "${GREEN}[1/5] 构建前端...${NC}"
cd frontend
npm install
npm run build
cd ..

# 2. 部署前端
echo -e "${GREEN}[2/5] 部署前端静态文件...${NC}"
sudo mkdir -p /var/www/tianchat
sudo cp -r frontend/dist/* /var/www/tianchat/
sudo chown -R www-data:www-data /var/www/tianchat
sudo chmod -R 755 /var/www/tianchat

# 3. 配置Nginx
echo -e "${GREEN}[3/5] 配置Nginx...${NC}"
sudo cp docker/nginx/mixed-nginx.conf /etc/nginx/sites-available/tianchat
sudo ln -sf /etc/nginx/sites-available/tianchat /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx

# 4. 启动后端
echo -e "${GREEN}[4/5] 启动后端Docker容器...${NC}"
docker-compose -f docker-compose-backend-only.yml down
docker-compose -f docker-compose-backend-only.yml build --no-cache
docker-compose -f docker-compose-backend-only.yml up -d

# 5. 等待服务启动
echo -e "${GREEN}[5/5] 等待服务启动...${NC}"
sleep 10

# 6. 验证
echo -e "${GREEN}=== 验证部署 ===${NC}"
docker-compose -f docker-compose-backend-only.yml ps
curl -f http://localhost:8001/health || exit 1

echo -e "${GREEN}=== 部署完成！ ===${NC}"
echo -e "前端: http://$(curl -s ifconfig.me)"
echo -e "后端: http://$(curl -s ifconfig.me)/api/health"
```

---

## 前端更新流程

### 方式1: 手动更新

```bash
# 本地构建
cd frontend
npm run build

# 上传到服务器
scp -r dist/* user@server:/var/www/tianchat/

# 或在服务器上拉取代码构建
git pull
cd frontend
npm run build
sudo cp -r dist/* /var/www/tianchat/
```

### 方式2: 自动化更新脚本

文件：`update-frontend.sh`

```bash
#!/bin/bash
set -e

echo "=== 更新前端 ==="

# 拉取最新代码
git pull

# 构建
cd frontend
npm install
npm run build
cd ..

# 部署
sudo cp -r frontend/dist/* /var/www/tianchat/
sudo chown -R www-data:www-data /var/www/tianchat

echo "=== 前端更新完成 ==="
```

---

## 后端管理

### 启动后端

```bash
docker-compose -f docker-compose-backend-only.yml up -d
```

### 查看日志

```bash
docker-compose -f docker-compose-backend-only.yml logs -f backend
```

### 重启后端

```bash
docker-compose -f docker-compose-backend-only.yml restart backend
```

### 更新后端

```bash
# 拉取代码
git pull

# 重建镜像
docker-compose -f docker-compose-backend-only.yml build backend

# 重启容器
docker-compose -f docker-compose-backend-only.yml up -d backend
```

---

## 环境变量配置

文件：`.env.production`

```bash
# JWT密钥
SECRET_KEY=your-secret-key-change-this

# 数据库配置
MYSQL_ROOT_PASSWORD=tianchat_root_password
MYSQL_DATABASE=tianchat
MYSQL_USER=tianchat
MYSQL_PASSWORD=tianchat_password

# Redis配置
REDIS_PASSWORD=redis_password

# CORS配置
CORS_ORIGINS=["https://yourdomain.com","https://www.yourdomain.com"]

# Token过期时间
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

---

## 优势总结

### ✅ 相比全Docker方案的优势

| 方面 | 全Docker | 混合方案 |
|-----|---------|---------|
| 前端构建时间 | 2-3分钟 | 30秒 ✅ |
| 前端更新速度 | 需重建镜像 | 直接复制文件 ✅ |
| 前端调试 | 困难 | 容易 ✅ |
| Docker镜像数量 | 4个 | 3个 ✅ |
| 磁盘占用 | 较大 | 较小 ✅ |
| 前端CDN支持 | 困难 | 容易 ✅ |
| 部署复杂度 | 中等 | 简单 ✅ |

### ✅ 适用场景

- ✅ **开发/测试环境** - 快速迭代前端
- ✅ **小型生产环境** - 单台服务器部署
- ✅ **前端频繁更新** - 无需重启后端
- ✅ **需要使用CDN** - 静态资源加速

### ❌ 不适用场景

- ❌ 大规模集群部署（建议使用全Docker + K8s）
- ❌ 需要完全容器化（CI/CD要求）
- ❌ 多服务器负载均衡（需要额外配置）

---

## 故障排查

### 前端404

```bash
# 检查文件是否存在
ls -la /var/www/tianchat/

# 检查Nginx配置
sudo nginx -t

# 查看Nginx日志
sudo tail -f /var/log/nginx/tianchat_error.log
```

### API 502错误

```bash
# 检查后端容器
docker-compose -f docker-compose-backend-only.yml ps backend

# 查看后端日志
docker-compose -f docker-compose-backend-only.yml logs backend

# 检查端口
curl http://localhost:8001/health
```

### WebSocket连接失败

```bash
# 检查Nginx WebSocket配置
grep -A 10 "location /ws/" /etc/nginx/sites-available/tianchat

# 测试WebSocket
wscat -c "ws://localhost/ws/test"
```

---

## 文件结构

```
TianChat/
├── backend/
│   ├── Dockerfile              ✅ 后端镜像
│   └── ...
├── frontend/
│   ├── src/                    ✅ 前端源码
│   ├── dist/                   ✅ 构建产物（部署到服务器）
│   └── ...
├── docker/
│   ├── nginx/
│   │   └── mixed-nginx.conf    ✅ Nginx配置
│   └── mysql/init/
│       └── 01-init.sql         ✅ 数据库初始化
├── docker-compose-backend-only.yml  ✅ 仅后端编排
├── deploy-mixed.sh             ✅ 混合部署脚本
├── update-frontend.sh          ✅ 前端更新脚本
└── .env.production             ✅ 生产环境变量
```

---

**最后更新**: 2025-03-01
