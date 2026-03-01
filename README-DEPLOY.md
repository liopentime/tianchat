# TianChat 部署指南（IP访问版本）

## 🚀 快速开始

### 混合部署方案（推荐）

**架构**: Nginx托管前端静态文件 + Docker运行后端

```
用户浏览器
    ↓
Nginx (80) - HTTP协议
    ├─→ 静态文件 (/var/www/tianchat)
    └─→ Docker后端 (:8001)
         ├─ MySQL
         └─ Redis
```

**访问方式**: `http://服务器IP`

**优势**:
- ✅ 部署简单（30秒构建前端）
- ✅ 更新快速（直接复制文件）
- ✅ 资源占用少（仅3个容器）
- ✅ 无需域名和SSL证书
- ✅ 前后端独立管理

---

## 📋 部署步骤

### 方式1: 一键部署（推荐）

```bash
# 运行自动化脚本
chmod +x deploy-mixed.sh
sudo ./deploy-mixed.sh
```

脚本会自动完成：
- ✅ 构建前端
- ✅ 部署静态文件
- ✅ 配置Nginx
- ✅ 启动后端容器
- ✅ 验证部署

### 方式2: 手动部署

#### 1. 构建前端

```bash
cd frontend
npm install
npm run build
```

#### 2. 部署前端静态文件

```bash
sudo mkdir -p /var/www/tianchat
sudo cp -r frontend/dist/* /var/www/tianchat/
sudo chown -R www-data:www-data /var/www/tianchat
```

#### 3. 配置Nginx

```bash
# 复制配置文件
sudo cp docker/nginx/mixed-nginx.conf /etc/nginx/sites-available/tianchat

# 启用站点
sudo ln -s /etc/nginx/sites-available/tianchat /etc/nginx/sites-enabled/

# 测试并重载
sudo nginx -t
sudo systemctl reload nginx
```

#### 4. 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑配置（修改密码和IP地址）
vi .env
```

**必须修改的配置**:
```bash
# 修改为你的服务器IP
CORS_ORIGINS=["http://192.168.1.100","http://localhost"]

# 修改密码
SECRET_KEY=你的JWT密钥
MYSQL_PASSWORD=你的数据库密码
REDIS_PASSWORD=你的Redis密码
```

#### 5. 启动后端服务

```bash
# 启动Docker容器
docker-compose up -d

# 查看日志
docker-compose logs -f

# 检查状态
docker-compose ps
```

---

## 🌐 访问应用

部署成功后，通过浏览器访问：

```
前端页面:  http://你的服务器IP
API健康:   http://你的服务器IP/api/health
API文档:   http://你的服务器IP/docs
```

**示例**（服务器IP为192.168.1.100）：
```
http://192.168.1.100          - 前端页面
http://192.168.1.100/api/health - 后端API
http://192.168.1.100/docs       - API文档
```

---

## 🛠️ 日常维护

### 更新前端

```bash
# 方式1: 使用脚本
./update-frontend.sh

# 方式2: 手动更新
cd frontend && npm run build
sudo cp -r dist/* /var/www/tianchat/
```

### 更新后端

```bash
# 拉取代码
git pull

# 重建并重启
docker-compose build backend
docker-compose up -d backend
```

### 查看日志

```bash
# 后端日志
docker-compose logs -f backend

# MySQL日志
docker-compose logs -f mysql

# Nginx访问日志
sudo tail -f /var/log/nginx/tianchat_access.log

# Nginx错误日志
sudo tail -f /var/log/nginx/tianchat_error.log
```

### 重启服务

```bash
# 重启后端
docker-compose restart backend

# 重载Nginx
sudo systemctl reload nginx

# 重启所有服务
docker-compose restart
```

---

## 🔧 配置说明

### Nginx配置

- **监听端口**: 80 (HTTP)
- **前端路径**: `/var/www/tianchat`
- **API代理**: `/api/*` → `localhost:8001`
- **WebSocket**: `/ws/*` → `localhost:8001`

### 环境变量

| 变量 | 说明 | 默认值 |
|-----|------|--------|
| `SECRET_KEY` | JWT密钥 | 必须修改 |
| `MYSQL_PASSWORD` | 数据库密码 | 必须修改 |
| `REDIS_PASSWORD` | Redis密码 | 必须修改 |
| `CORS_ORIGINS` | 允许的IP | 配置服务器IP |
| `SERVER_IP` | 服务器IP地址 | 192.168.1.100 |

---

## 🔐 安全建议

### 1. 修改默认密码

```bash
vi .env
# 修改以下配置：
SECRET_KEY=新的随机密钥
MYSQL_PASSWORD=新的数据库密码
REDIS_PASSWORD=新的Redis密码
```

### 2. 配置防火墙

```bash
# 开放HTTP端口
sudo ufw allow 80/tcp

# 如果需要SSH
sudo ufw allow 22/tcp

# 启用防火墙
sudo ufw enable
```

### 3. 限制API文档访问（生产环境）

编辑Nginx配置，限制API文档访问：

```nginx
location /docs {
    proxy_pass http://127.0.0.1:8001;
    # 仅允许特定IP访问
    allow 192.168.1.0/24;  # 允许内网
    deny all;              # 拒绝其他
}
```

### 4. 定期备份数据

```bash
# 备份数据库
docker-compose exec mysql mysqldump -u root -p tianchat > backup_$(date +%Y%m%d).sql

# 备份前端
tar czf frontend_backup_$(date +%Y%m%d).tar.gz /var/www/tianchat
```

---

## 🔍 故障排查

### 前端404错误

**症状**: 浏览器访问显示404

**解决**:
```bash
# 1. 检查文件是否存在
ls -la /var/www/tianchat/

# 2. 检查Nginx配置
sudo nginx -t

# 3. 查看Nginx错误日志
sudo tail -f /var/log/nginx/tianchat_error.log

# 4. 确认Nginx有访问权限
sudo chown -R www-data:www-data /var/www/tianchat
```

### API 502错误

**症状**: API请求返回502 Bad Gateway

**解决**:
```bash
# 1. 检查后端容器状态
docker-compose ps backend

# 2. 查看后端日志
docker-compose logs backend

# 3. 检查后端是否正常运行
curl http://localhost:8001/health

# 4. 重启后端容器
docker-compose restart backend
```

### CORS错误

**症状**: 浏览器控制台显示CORS policy错误

**解决**:
```bash
# 1. 检查.env中的CORS配置
cat .env | grep CORS_ORIGINS

# 2. 确保包含你的服务器IP
# 例如: CORS_ORIGINS=["http://192.168.1.100","http://localhost"]

# 3. 修改后重启后端
docker-compose restart backend
```

### WebSocket连接失败

**症状**: 聊天功能无法连接

**解决**:
```bash
# 1. 检查Nginx WebSocket配置
grep -A 10 "location /ws/" /etc/nginx/sites-available/tianchat

# 2. 确认proxy_set_header配置正确

# 3. 重载Nginx
sudo systemctl reload nginx
```

---

## 📁 目录结构

```
TianChat/
├── docker-compose.yml              # Docker编排（仅后端）
├── .env.example                    # 环境变量模板
├── deploy-mixed.sh                 # 一键部署脚本
├── update-frontend.sh              # 前端更新脚本
│
├── backend/
│   ├── Dockerfile                  # 后端镜像
│   └── ...
│
├── frontend/
│   ├── src/                        # 前端源码
│   ├── dist/                       # 构建产物（部署到/var/www/tianchat）
│   └── ...
│
├── docker/
│   ├── nginx/
│   │   └── mixed-nginx.conf        # Nginx配置（IP访问版本）
│   └── mysql/
│       └── init/
│           └── 01-init.sql         # 数据库初始化
│
└── docs/
    ├── MIXED_DEPLOYMENT.md         # 详细部署指南
    └── MIXED_QUICKSTART.md         # 快速开始
```

---

## 📚 详细文档

- 📖 [详细部署指南](docs/MIXED_DEPLOYMENT.md)
- 📖 [快速开始](docs/MIXED_QUICKSTART.md)
- 📖 [方案对比](docs/DEPLOYMENT_COMPARISON.md)

---

## 🚀 升级到HTTPS（可选）

如果以后需要使用HTTPS和域名，可以：

1. 购买域名
2. 配置DNS解析
3. 申请SSL证书（Let's Encrypt）
4. 修改Nginx配置添加SSL

详细步骤请查看相关文档。

---

**最后更新**: 2025-03-01
**访问方式**: HTTP + IP地址
**推荐场景**: 内网环境、测试环境、快速部署
