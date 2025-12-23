# DCloud智能网盘 - 前端项目

## 项目介绍

基于 Vue 3 + Element Plus 开发的智能网盘前端系统，完整对接后端所有API功能。

## 功能清单

### ✅ 已实现的功能

1. **用户系统**
   - 用户注册
   - 用户登录
   - 头像上传
   - 个人信息展示

2. **文件管理**
   - 文件列表查询
   - 文件夹创建
   - 文件上传（小文件）
   - 文件重命名
   - 文件删除（批量）
   - 文件移动（批量）
   - 文件复制（批量）
   - 文件夹树形结构

3. **分享功能**
   - 创建分享链接
   - 分享列表管理
   - 取消分享
   - 访问分享（公开/私密）
   - 文件转存

4. **回收站**
   - 回收站列表
   - 文件恢复
   - 彻底删除

5. **个人中心**
   - 用户信息展示
   - 存储空间统计

## 技术栈

- Vue 3.4
- Vite 5.0
- Vue Router 4.2
- Pinia 2.1
- Element Plus 2.5
- Axios 1.6

## 安装步骤

```bash
# 1. 进入前端目录
cd dcloud-aipan-web

# 2. 安装依赖
npm install

# 3. 启动开发服务器
npm run dev

# 4. 构建生产版本
npm run build
```

## 配置说明

后端API地址配置在 `vite.config.js`：

```javascript
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://localhost:9090',  // 后端地址
      changeOrigin: true
    }
  }
}
```

## 项目结构

```
dcloud-aipan-web/
├── src/
│   ├── api/              # API接口封装
│   │   ├── request.js    # Axios配置
│   │   ├── account.js    # 账户相关API
│   │   ├── file.js       # 文件相关API
│   │   ├── share.js      # 分享相关API
│   │   └── recycle.js    # 回收站相关API
│   ├── views/            # 页面组件
│   │   ├── Login.vue     # 登录页
│   │   ├── Register.vue  # 注册页
│   │   ├── Layout.vue    # 主布局
│   │   ├── Files.vue     # 文件管理
│   │   ├── Share.vue     # 我的分享
│   │   ├── Recycle.vue   # 回收站
│   │   ├── Profile.vue   # 个人中心
│   │   └── ShareView.vue # 分享查看
│   ├── stores/           # 状态管理
│   │   └── user.js       # 用户状态
│   ├── router/           # 路由配置
│   │   └── index.js
│   ├── App.vue           # 根组件
│   └── main.js           # 入口文件
├── index.html
├── vite.config.js
└── package.json
```

## API接口映射

所有API路径已精确匹配后端接口：

### 账户模块 (`/api/account/v1`)
- POST `/register` - 注册
- POST `/login` - 登录
- POST `/upload_avatar` - 上传头像
- GET `/detail` - 获取用户详情

### 文件模块 (`/api/file/v1`)
- GET `/list` - 文件列表
- POST `/create_folder` - 创建文件夹
- POST `/rename_file` - 重命名
- GET `/folder/tree` - 文件树
- POST `/upload` - 上传文件
- POST `/second_upload` - 秒传
- POST `/move_batch` - 批量移动
- POST `/copy_batch` - 批量复制
- POST `/del_batch` - 批量删除
- POST `/init_file_chunk_task` - 初始化分片上传
- GET `/get_file_chunk_upload_url/{identifier}/{partNumber}` - 获取分片上传地址
- POST `/merge_file_chunk` - 合并分片
- GET `/chunk_upload_progress/{identifier}` - 上传进度

### 分享模块 (`/api/share/v1`)
- GET `/list` - 分享列表
- POST `/create` - 创建分享
- POST `/cancel` - 取消分享
- GET `/visit` - 访问分享
- POST `/check_share_code` - 校验分享码
- GET `/detail` - 分享详情
- POST `/list_share_file` - 分享文件列表
- POST `/transfer` - 文件转存

### 回收站模块 (`/api/recycle/v1`)
- GET `/list` - 回收站列表
- POST `/delete` - 彻底删除
- POST `/restore` - 恢复文件

## 使用说明

### 1. 启动后端服务

确保后端Spring Boot服务已启动在 `http://localhost:9090`

### 2. 启动前端

```bash
npm run dev
```

访问：http://localhost:3000

### 3. 测试账号

使用后端创建的管理员账号：
- 用户名: admin
- 密码: admin123

或注册新账号进行测试。

## 开发建议

1. **API调试**: 使用浏览器开发者工具查看网络请求
2. **Token管理**: Token存储在localStorage中
3. **错误处理**: 统一在axios拦截器中处理
4. **路由守卫**: 未登录自动跳转登录页

## 常见问题

### 1. 跨域问题
已通过Vite代理解决，确保配置正确。

### 2. 文件上传失败
检查后端MinIO配置是否正确。

### 3. Token失效
Token存储在localStorage，清除浏览器缓存后需重新登录。

## 后续扩展

可以添加的功能：
- 大文件分片上传UI
- 文件预览功能
- 在线编辑功能
- 多语言支持
- 主题切换

## License

MIT