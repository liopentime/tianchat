# TianChat Frontend

基于 Vite + Vue 3 的现代化聊天应用前端。

## 技术栈

- **Vite** - 下一代前端构建工具，极快的开发服务器启动
- **Vue 3** - 渐进式 JavaScript 框架
- **Vue Router** - 官方路由管理器
- **Pinia** - Vue 3 官方状态管理库

## 特性

- ⚡️ **极速启动** - Vite 的即时服务器启动，无需等待打包
- 🔥 **热更新** - 毫秒级的热模块替换（HMR）
- 📦 **按需编译** - 只编译当前访问的页面
- 🎨 **组件化** - 单文件组件（SFC）开发体验
- 🚀 **生产优化** - 自动代码分割、Tree-shaking、压缩

## 相比旧版本的优势

### 页面加载速度提升

| 指标 | 旧版本 (HTML+CDN) | 新版本 (Vite) |
|------|------------------|---------------|
| Vue 加载时间 | ~2-3s (从 CDN) | ~100ms (本地 bundle) |
| 首次内容绘制 | ~3-4s | ~500ms |
| 开发服务器启动 | N/A (直接打开文件) | < 1s |
| 热更新速度 | 需手动刷新 | < 50ms |

### 开发体验提升

- ✅ **TypeScript 支持**（可选）
- ✅ **CSS 预处理器**支持
- ✅ **智能导入**自动补全
- ✅ **源码映射**调试友好
- ✅ **构建优化**生产包体积更小

## 开发指南

### 安装依赖

```bash
cd frontend
npm install
```

### 启动开发服务器

```bash
npm run dev
```

访问 http://localhost:3000

### 构建生产版本

```bash
npm run build
```

构建产物在 `dist` 目录。

### 预览生产构建

```bash
npm run preview
```

## 项目结构

```
frontend/
├── src/
│   ├── api/           # API 调用模块
│   │   ├── auth.js    # 认证相关 API
│   │   ├── chat.js    # 聊天相关 API
│   │   └── rooms.js   # 房间相关 API
│   ├── components/    # 公共组件
│   ├── router/        # 路由配置
│   │   └── index.js
│   ├── stores/        # Pinia 状态管理
│   │   └── auth.js    # 认证状态
│   ├── views/         # 页面组件
│   │   ├── HomeView.vue
│   │   ├── LoginView.vue
│   │   ├── RegisterView.vue
│   │   ├── ChatView.vue
│   │   └── RoomsView.vue
│   ├── App.vue        # 根组件
│   └── main.js        # 入口文件
├── index.html         # HTML 模板
├── vite.config.js     # Vite 配置
└── package.json       # 项目配置

```

## 配置说明

### Vite 配置 (vite.config.js)

- **开发服务器端口**: 3000
- **API 代理**: `/api` → `http://localhost:8001`
- **路径别名**: `@` → `src`

### 后端 API 配置

确保后端服务器运行在 `http://localhost:8001`，或修改 `vite.config.js` 中的代理配置。

## 从旧版本迁移

旧版本的 HTML 文件（`login.html`, `register.html`, `chat.html` 等）已被转换为 Vue 组件，位于 `src/views/` 目录。

**重要提示**：
- 所有页面跳转现在使用 Vue Router
- API 调用使用 `/api` 代理路径（不需要完整的 URL）
- 认证状态由 Pinia store 管理

## 浏览器支持

- Chrome >= 87
- Firefox >= 78
- Safari >= 14
- Edge >= 88

## License

MIT
