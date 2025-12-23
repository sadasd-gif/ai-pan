# 小滴课堂 AI云盘 - Android Mini App

基于现有云盘项目的Android轻量级客户端，支持文件管理、上传下载、AI智能分类等核心功能。

## 📱 功能特性

### 核心功能
- ✅ **用户认证** - 登录/注册/Token管理
- ✅ **文件管理** - 浏览、创建、重命名、删除、移动、复制
- ✅ **文件上传** - 支持普通上传和秒传
- ✅ **文件夹导航** - 树形结构浏览，支持返回导航
- ✅ **回收站** - 文件回收和恢复

### AI智能功能
- 🤖 **智能分类** - 自动识别文件类型和内容
- 🏷️ **智能标签** - AI生成文件标签
- 📝 **内容摘要** - 文档内容智能提取
- 🔍 **智能搜索** - 基于AI的语义搜索
- 💬 **AI助手** - 智能对话和文件操作

### 分享功能
- 🔗 **文件分享** - 生成分享链接
- ⏰ **有效期管理** - 设置分享时效
- 🔒 **密码保护** - 可选密码验证

## 🏗️ 技术架构

### 技术栈
- **语言**: Kotlin
- **最低SDK**: Android 7.0 (API 24)
- **目标SDK**: Android 14 (API 34)
- **架构**: MVVM + Repository
- **网络**: Retrofit2 + OkHttp3
- **异步**: Kotlin Coroutines
- **依赖注入**: 手动注入
- **UI**: Material Design 3

### 项目结构
```
app/src/main/java/net/xdclass/aipan/miniapp/
├── AiPanApplication.kt          # Application类
├── data/                         # 数据层
│   ├── model/                   # 数据模型
│   │   └── Models.kt           # API模型定义
│   └── repository/              # 数据仓库
│       ├── AuthRepository.kt   # 认证仓库
│       └── FileRepository.kt   # 文件仓库
├── network/                      # 网络层
│   ├── ApiService.kt           # API接口定义
│   └── RetrofitClient.kt       # Retrofit配置
└── ui/                          # UI层
    ├── adapter/                 # 适配器
    │   └── FileListAdapter.kt  # 文件列表适配器
    ├── auth/                    # 认证相关
    │   ├── LoginActivity.kt    # 登录页
    │   └── RegisterActivity.kt # 注册页
    ├── main/                    # 主页面
    │   └── MainActivity.kt     # 文件列表主页
    ├── upload/                  # 上传功能
    │   └── UploadActivity.kt   # 上传页面
    └── ai/                      # AI功能
        └── AIClassificationActivity.kt
```

## 🚀 快速开始

### 环境要求
- Android Studio Hedgehog (2023.1.1) 或更高版本
- JDK 17
- Android SDK 34
- Gradle 8.2+

### 配置步骤

1. **克隆项目**
```bash
cd android-miniapp
```

2. **配置API地址**

编辑 `app/build.gradle`，修改API基础地址：
```gradle
buildConfigField "String", "API_BASE_URL", '"http://YOUR_SERVER_IP:8080"'
```

将 `YOUR_SERVER_IP` 替换为你的服务器IP地址。

3. **同步依赖**
```bash
./gradlew sync
```

4. **运行应用**
- 连接Android设备或启动模拟器
- 点击 Run 按钮或执行: `./gradlew installDebug`

## 📦 依赖库

### 核心依赖
```gradle
// AndroidX
androidx.core:core-ktx:1.12.0
androidx.appcompat:appcompat:1.6.1
com.google.android.material:material:1.11.0

// Lifecycle & ViewModel
androidx.lifecycle:lifecycle-viewmodel-ktx:2.7.0
androidx.lifecycle:lifecycle-livedata-ktx:2.7.0

// 网络
com.squareup.retrofit2:retrofit:2.9.0
com.squareup.retrofit2:converter-gson:2.9.0
com.squareup.okhttp3:okhttp:4.12.0

// 协程
org.jetbrains.kotlinx:kotlinx-coroutines-android:1.7.3

// 数据存储
androidx.datastore:datastore-preferences:1.0.0

// 图片加载
com.github.bumptech.glide:glide:4.16.0
```

## 🔧 配置说明

### 网络配置

1. **开发环境** (local.properties或app/build.gradle)
```properties
API_BASE_URL=http://192.168.1.100:8080
```

2. **生产环境**
```properties
API_BASE_URL=https://api.yourdomain.com
```

### 权限说明

应用需要以下权限：
- `INTERNET` - 网络访问
- `ACCESS_NETWORK_STATE` - 网络状态检测
- `READ_EXTERNAL_STORAGE` - 读取文件(Android 12及以下)
- `WRITE_EXTERNAL_STORAGE` - 写入文件(Android 12及以下)
- `READ_MEDIA_IMAGES` - 读取图片(Android 13+)
- `READ_MEDIA_VIDEO` - 读取视频(Android 13+)
- `READ_MEDIA_AUDIO` - 读取音频(Android 13+)
- `CAMERA` - 相机访问

## 🎨 主要功能界面

### 1. 登录注册
- 用户名密码登录
- 新用户注册
- Token自动管理

### 2. 文件列表
- 网格/列表视图切换
- 文件夹导航
- 下拉刷新
- 文件操作菜单

### 3. 文件上传
- 单文件上传
- 批量上传
- 上传进度显示
- 秒传检测

### 4. AI功能
- 一键智能分类
- 查看分类结果
- AI标签展示
- 智能搜索

## 🔌 API接口对接

### 认证接口
```kotlin
POST /api/account/v1/register  # 注册
POST /api/account/v1/login     # 登录
```

### 文件管理接口
```kotlin
GET  /api/file/v1/list                    # 文件列表
POST /api/file/v1/create_folder          # 创建文件夹
POST /api/file/v1/rename_file            # 重命名
POST /api/file/v1/upload                 # 上传
POST /api/file/v1/second_upload          # 秒传检测
POST /api/file/v1/move_batch             # 批量移动
POST /api/file/v1/del_batch              # 批量删除
GET  /api/file/v1/folder/tree            # 文件树
```

### AI接口
```kotlin
POST /api/ai/v1/classify           # 文件分类
GET  /api/ai/v1/classifications    # 分类列表
POST /api/ai/v1/auto-process       # 自动处理
GET  /api/ai/v1/search             # 智能搜索
```

## 🐛 调试指南

### 查看日志
```bash
adb logcat | grep "AiPan"
```

### 网络调试
应用已集成OkHttp日志拦截器，Debug模式下会打印详细的网络请求日志。

### 常见问题

1. **无法连接服务器**
   - 确认服务器IP和端口是否正确
   - 确认手机和服务器在同一网络
   - 确认服务器防火墙已开放端口

2. **上传失败**
   - 检查存储权限是否授予
   - 确认文件大小未超过限制
   - 查看服务器日志

3. **登录失败**
   - 确认用户名密码正确
   - 检查网络连接
   - 查看API响应错误信息

## 📝 开发计划

### v1.0 (当前版本)
- [x] 基础文件管理
- [x] 用户认证
- [x] 文件上传
- [x] AI分类集成

### v1.1 (计划中)
- [ ] 大文件分片上传
- [ ] 文件下载管理
- [ ] 离线缓存
- [ ] 深色模式

### v1.2 (规划中)
- [ ] 图片预览
- [ ] 视频播放
- [ ] 文档在线查看
- [ ] 分享功能完善

### v2.0 (未来)
- [ ] AI助手对话
- [ ] 智能相册
- [ ] 协作功能
- [ ] 多账户切换

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

### 提交代码规范
- 遵循Kotlin编码规范
- 添加必要的注释
- 更新相关文档
- 通过单元测试

## 📄 许可证

Copyright © 2024 小滴课堂

## 📞 联系方式

- 官网: https://xdclass.net
- 问题反馈: 通过GitHub Issues

## 🙏 致谢

感谢小滴课堂提供的云盘后端服务支持。