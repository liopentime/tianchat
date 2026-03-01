# TianChat 快速部署指南（IP访问版本）

## 🎯 5分钟快速部署

### 前置要求

- 服务器操作系统：Ubuntu/Debian/CentOS
- 已安装Node.js和npm
- 已安装Docker和Docker Compose
- 服务器IP地址（例如：192.168.1.100）

---

## 🚀 一键部署

```bash
# 1. 运行部署脚本
chmod +x deploy-mixed.sh
sudo ./deploy-mixed.sh

# 2. 等待部署完成（约3-5分钟）

# 3. 浏览器访问
# http://你的服务器IP
```

**就这么简单！** 脚本会自动完成所有配置。

---

## 📝 手动部署（3步）

### 步骤1: 构建并部署前端

```bash
# 进入前端目录
cd frontend

# 安装依赖并构建
npm install
npm run build

# 部署到Nginx
sudo mkdir -p /var/www/tianchat
sudo cp -r dist/* /var/www/tianchat/
sudo chown -R www-data:www-data /var/www/tianchat
```

### 步骤2: 配置Nginx

```bash
# 复制配置
sudo cp docker/nginx/mixed-nginx.conf /etc/nginx/sites-available/tianchat

# 启用站点
sudo ln -s /etc/nginx/sites-available/tianchat /etc/nginx/sites-enabled/

# 重载Nginx
sudo nginx -t && sudo systemctl reload nginx
```

### 步骤3: 启动后端

```bash
# 配置环境变量
cp .env.example .env
vi .env  # 修改CORS_ORIGINS为你的服务器IP

# 启动容器
docker-compose up -d
```

---

## 🌐 访问应用

部署成功后，访问：

```
http://你的服务器IP
```

**示例**：
```
http://192.168.1.100
http://192.168.1.100/api/health
http://192.168.1.100/docs
```

---

## ⚙️ 必须配置项

### 1. 修改CORS配置

编辑 `.env` 文件：

```bash
# 修改为你的服务器IP
CORS_ORIGINS=["http://192.168.1.100","http://localhost"]
```

### 2. 修改密码

```bash
SECRET_KEY=your-secret-key-change-me
MYSQL_PASSWORD=your-db-password
REDIS_PASSWORD=your-redis-password
```

### 3. 重启后端

```bash
docker-compose restart backend
```

---

## 🔄 日常更新

### 更新前端

```bash
./update-frontend.sh
```

或手动：

```bash
cd frontend && npm run build
sudo cp -r dist/* /var/www/tianchat/
```

### 更新后端

```bash
git pull
docker-compose build backend && docker-compose up -d backend
```

---

## 🔧 常用命令

```bash
# 查看后端日志
docker-compose logs -f backend

# 查看所有服务状态
docker-compose ps

# 重启后端
docker-compose restart backend

# 查看Nginx日志
sudo tail -f /var/log/nginx/tianchat_access.log
```

---

## ❓ 常见问题

### Q: 浏览器无法访问？

```bash
# 1. 检查Nginx是否运行
sudo systemctl status nginx

# 2. 检查防火墙
sudo ufw status
sudo ufw allow 80/tcp

# 3. 检查前端文件
ls -la /var/www/tianchat/
```

### Q: API返回502错误？

```bash
# 检查后端容器
docker-compose ps

# 查看后端日志
docker-compose logs backend

# 重启后端
docker-compose restart backend
```

### Q: CORS错误？

```bash
# 检查.env配置
cat .env | grep CORS

# 确保包含你的服务器IP
CORS_ORIGINS=["http://192.168.1.100","http://localhost"]

# 重启后端
docker-compose restart backend
```

---

## 📊 部署架构

```
用户浏览器 (http://服务器IP)
    ↓
Nginx (:80)
    ├─→ /var/www/tianchat (前端静态文件)
    └─→ localhost:8001 (Docker后端)
         ├─ MySQL (Docker)
         └─ Redis (Docker)
```

---

## 🔐 安全建议

1. **修改默认密码** - 编辑 `.env` 文件
2. **配置防火墙** - `sudo ufw allow 80/tcp`
3. **定期备份** - 备份数据库和前端文件
4. **限制API文档** - 生产环境注释掉docs相关配置

---

## 📚 更多文档

- [详细部署指南](MIXED_DEPLOYMENT.md)
- [故障排查](../README-DEPLOY.md#故障排查)

---

**最后更新**: 2025-03-01
**访问方式**: HTTP + IP地址
