# TianChat - 实时聊天应用

基于Vue3 + FastAPI + WebSocket的实时聊天应用

## 🌟 特性

- ✅ **实时聊天** - WebSocket长连接，低延迟消息推送
- ✅ **多房间支持** - 创建和加入不同聊天室
- ✅ **好友系统** - 添加好友，私聊功能
- ✅ **在线用户** - 实时显示在线状态
- ✅ **JWT认证** - 安全的用户认证机制
- ✅ **响应式设计** - 适配桌面和移动端

## 🛠️ 技术栈

### 前端
- **框架**: Vue 3 + Vite
- **状态管理**: Pinia
- **路由**: Vue Router
- **实时通信**: WebSocket API

### 后端
- **框架**: FastAPI (Python 3.11)
- **数据库**: MySQL 8.0
- **缓存**: Redis 7
- **认证**: JWT (python-jose)
- **实时通信**: WebSocket

## 📦 快速部署

### 前置要求

- Node.js 18+
- Python 3.11+
- Docker & Docker Compose
- Nginx

### 一键部署

```bash
# 克隆项目
git clone https://github.com/yourusername/TianChat.git
cd TianChat

# 运行部署脚本
chmod +x deploy-mixed.sh
sudo ./deploy-mixed.sh

# 访问应用
# http://你的服务器IP
```

详细部署说明请查看：[部署指南](README-DEPLOY.md)

## 🌐 访问地址

部署完成后：

```
前端页面:  http://你的服务器IP
API文档:   http://你的服务器IP/docs
健康检查:  http://你的服务器IP/api/health
```

## 📁 项目结构

```
TianChat/
├── backend/                 # 后端代码
│   ├── api/                # API路由
│   ├── core/               # 核心模块
│   ├── schemas/            # 数据模型
│   ├── services/           # 业务逻辑
│   └── Dockerfile          # 后端镜像
│
├── frontend/               # 前端代码
│   ├── src/
│   │   ├── api/           # API调用
│   │   ├── components/    # Vue组件
│   │   ├── router/        # 路由配置
│   │   ├── stores/        # 状态管理
│   │   └── views/         # 页面组件
│   └── package.json
│
├── docker/                 # Docker配置
│   ├── nginx/
│   │   └── mixed-nginx.conf
│   └── mysql/
│       └── init/
│           └── 01-init.sql
│
├── docker-compose.yml      # Docker编排
├── .env.example            # 环境变量模板
├── deploy-mixed.sh         # 一键部署脚本
└── update-frontend.sh      # 前端更新脚本
```

## 🔄 日常维护

### 更新前端

```bash
./update-frontend.sh
```

### 更新后端

```bash
git pull
docker-compose build backend
docker-compose up -d backend
```

### 查看日志

```bash
# 后端日志
docker-compose logs -f backend

# Nginx日志
sudo tail -f /var/log/nginx/tianchat_access.log
```

## 🔧 配置说明

### 环境变量

复制 `.env.example` 为 `.env` 并修改：

```bash
# JWT密钥（必须修改）
SECRET_KEY=your-secret-key

# 数据库密码（必须修改）
MYSQL_PASSWORD=your-password

# Redis密码（必须修改）
REDIS_PASSWORD=your-password

# CORS配置（添加你的服务器IP）
CORS_ORIGINS=["http://192.168.1.100","http://localhost"]
```

## 📚 文档

- [部署指南](README-DEPLOY.md) - 详细部署说明
- [快速开始](docs/MIXED_QUICKSTART.md) - 5分钟快速部署
- [架构说明](docs/MIXED_DEPLOYMENT.md) - 架构详解

## 🔐 安全建议

1. **修改默认密码** - 编辑 `.env` 文件
2. **配置防火墙** - `sudo ufw allow 80/tcp`
3. **定期备份** - 备份数据库和配置文件
4. **生产环境** - 建议配置HTTPS和域名

## ❓ 常见问题

### Q: 如何修改服务器IP？

编辑 `.env` 文件中的 `CORS_ORIGINS` 配置。

### Q: API返回502错误？

检查后端容器状态：`docker-compose ps`

### Q: 前端无法访问？

检查Nginx配置和前端文件：`ls -la /var/www/tianchat/`

更多问题请查看：[部署指南](README-DEPLOY.md#故障排查)

## 🚀 未来计划

- [ ] 添加图片上传功能
- [ ] 支持文件传输
- [ ] 语音消息
- [ ] 群组管理功能
- [ ] 消息已读状态
- [ ] 移动端App

## 📄 许可证

MIT License

## 👥 贡献

欢迎提交Issue和Pull Request！

---

**最后更新**: 2025-03-01
**访问方式**: HTTP + IP地址
