# TianChat 前端部署指南（IP访问版）

## 📋 服务器信息
- **服务器IP**: 123.57.167.114
- **访问地址**: http://123.57.167.114

---

## 🚀 快速部署（5分钟完成）

### 第一步：安装 Nginx

登录你的阿里云服务器（使用 SSH 工具如 PuTTY 或 Git Bash）：

```bash
# Ubuntu/Debian 系统
sudo apt update
sudo apt install nginx -y

# CentOS/RHEL 系统
sudo yum install nginx -y
```

启动 Nginx：
```bash
sudo systemctl start nginx
sudo systemctl enable nginx
```

### 第二步：创建网站目录

```bash
# 创建部署目录
sudo mkdir -p /var/www/tianchat

# 设置权限（Ubuntu）
sudo chown -R www-data:www-data /var/www/tianchat
sudo chmod -R 755 /var/www/tianchat

# 或者 CentOS
# sudo chown -R nginx:nginx /var/www/tianchat
# sudo chmod -R 755 /var/www/tianchat
```

### 第三步：配置防火墙

**阿里云安全组配置（必须）：**
1. 登录 [阿里云控制台](https://ecs.console.aliyun.com/)
2. 选择你的 ECS 实例
3. 点击「安全组」→「配置规则」
4. 添加入方向规则：
   - 端口范围: 80/80
   - 授权对象: 0.0.0.0/0
   - 协议: TCP

**服务器防火墙配置（如果启用）：**

```bash
# Ubuntu (UFW)
sudo ufw allow 80/tcp
sudo ufw status

# CentOS (firewalld)
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --reload
```

### 第四步：本地构建前端

**在你的本地电脑操作：**

```bash
# 进入前端目录
cd frontend

# 安装依赖（首次需要）
npm install

# 构建生产版本
npm run build
```

构建完成后会生成 `dist` 目录。

### 第五步：上传文件到服务器

**方法一：使用 SCP（Git Bash）**

```bash
# 在前端目录下执行
scp -r dist/* root@123.57.167.114:/var/www/tianchat/dist/
```

**方法二：使用文件传输工具（推荐新手）**

1. 下载 [WinSCP](https://winscp.net/) 或 [FileZilla](https://filezilla-project.org/)
2. 连接信息：
   - 主机: 123.57.167.114
   - 用户名: root
   - 密码: 你的服务器密码
3. 将 `dist` 目录下的所有文件上传到 `/var/www/tianchat/dist/`

### 第六步：配置 Nginx

**上传配置文件到服务器：**

```bash
# 在本地使用 WinSCP 或 SCP 上传 nginx-ip.conf
# 或者直接在服务器上创建配置文件
```

**登录服务器编辑配置：**

```bash
# SSH 登录服务器
ssh root@123.57.167.114

# 创建 Nginx 配置文件
sudo nano /etc/nginx/sites-available/tianchat
```

**复制以下内容到配置文件：**

```nginx
server {
    listen 80;
    server_name 123.57.167.114;

    root /var/www/tianchat/dist;
    index index.html;

    charset utf-8;

    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript application/javascript application/json;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://localhost:8001;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
        expires 30d;
    }
}
```

保存并退出（按 `Ctrl+X`，然后 `Y`，再按 `Enter`）。

**启用站点：**

```bash
# Ubuntu/Debian
sudo ln -s /etc/nginx/sites-available/tianchat /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default

# CentOS/RHEL
sudo cp /etc/nginx/sites-available/tianchat /etc/nginx/conf.d/tianchat.conf
```

### 第七步：测试并重启 Nginx

```bash
# 测试配置是否正确
sudo nginx -t

# 如果显示 "test is successful"，则重启 Nginx
sudo systemctl restart nginx

# 检查 Nginx 状态
sudo systemctl status nginx
```

### 第八步：访问网站

打开浏览器，访问：**http://123.57.167.114**

---

## 🔧 配置后端 API 地址

重要：你需要确保后端服务也在服务器上运行，并修改 Nginx 配置中的 `proxy_pass` 地址。

### 查找后端服务地址

```bash
# 在服务器上查看后端服务运行的端口
netstat -tlnp | grep python
# 或
ss -tlnp | grep python
```

假设你的后端运行在端口 8001，则配置正确。如果是其他端口，需要修改 Nginx 配置：

```nginx
location /api {
    proxy_pass http://localhost:你的端口号;
    ...
}
```

修改后记得重启 Nginx：
```bash
sudo systemctl restart nginx
```

---

## 🔄 更新网站

当代码有更新时：

**本地操作：**
```bash
cd frontend
npm run build
```

**上传到服务器：**
```bash
scp -r dist/* root@123.57.167.114:/var/www/tianchat/dist/
```

无需重启 Nginx，刷新浏览器即可看到更新。

---

## 🐛 故障排查

### 1. 无法访问网站

**检查 Nginx 状态：**
```bash
sudo systemctl status nginx
```

**检查错误日志：**
```bash
sudo tail -f /var/log/nginx/error.log
```

**确认文件存在：**
```bash
ls -la /var/www/tianchat/dist/
```

应该能看到 `index.html` 文件。

### 2. 502 Bad Gateway

**原因：** 后端服务未运行或端口错误

**解决：**
```bash
# 检查后端服务是否运行
netstat -tlnp | grep 8001

# 启动后端服务（假设在 /root/backend 目录）
cd /root/backend
python manage.py runserver 0.0.0.0:8001
```

### 3. API 请求失败

**检查 Nginx 配置：**
```bash
# 测试 API 代理
curl http://localhost/api/login

# 查看后端日志
```

### 4. 页面空白

**打开浏览器开发者工具（F12）：**
- 查看 Console 标签页是否有 JavaScript 错误
- 查看 Network 标签页确认资源是否加载成功

**清除浏览器缓存：**
- 按 `Ctrl+Shift+Delete` 清除缓存
- 或按 `Ctrl+F5` 强制刷新

---

## 📊 一键部署脚本（可选）

创建一个自动化脚本 `deploy.sh`：

```bash
#!/bin/bash

echo "开始部署 TianChat 前端..."

# 本地构建
echo "正在构建..."
npm run build

# 上传到服务器
echo "正在上传..."
scp -r dist/* root@123.57.167.114:/var/www/tianchat/dist/

echo "部署完成！访问 http://123.57.167.114"
```

使用方法：
```bash
chmod +x deploy.sh
./deploy.sh
```

---

## ✅ 部署检查清单

部署前：
- [ ] 已开放阿里云安全组 80 端口
- [ ] 服务器已安装 Nginx
- [ ] 已创建 `/var/www/tianchat` 目录
- [ ] 本地构建成功（有 dist 目录）

部署后：
- [ ] Nginx 配置测试通过 (`nginx -t`)
- [ ] Nginx 已重启
- [ ] 浏览器可以访问 http://123.57.167.114
- [ ] 页面正常显示
- [ ] API 请求正常

---

## 🎯 下一步建议

1. **购买域名**（可选）：在阿里云购买域名，提升专业度
2. **配置 HTTPS**（可选）：使用 Let's Encrypt 免费证书
3. **配置 CDN**（可选）：使用阿里云 CDN 加速访问
4. **自动化部署**：配置 Git Hook 或 CI/CD 自动部署

---

## 📞 需要帮助？

遇到问题请按以下顺序排查：
1. 查看本文档的「故障排查」章节
2. 检查 Nginx 错误日志
3. 检查浏览器控制台错误信息

祝部署顺利！🎉
