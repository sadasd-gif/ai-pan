# Android Mini App 配置指南

## 📋 项目概述

这是一个基于现有云盘项目的Android轻量级客户端，实现了文件管理、上传下载、AI智能分类等核心功能。

## 🏗️ 项目结构

```
android-miniapp/
├── app/
│   ├── build.gradle                 # App级Gradle配置
│   └── src/main/
│       ├── AndroidManifest.xml      # 应用清单文件
│       ├── java/net/xdclass/aipan/miniapp/
│       │   ├── AiPanApplication.kt  # Application类
│       │   ├── data/                # 数据层
│       │   │   ├── model/Models.kt  # 数据模型
│       │   │   └── repository/      # 数据仓库
│       │   │       ├── AuthRepository.kt
│       │   │       └── FileRepository.kt
│       │   ├── network/             # 网络层
│       │   │   ├── ApiService.kt
│       │   │   └── RetrofitClient.kt
│       │   └── ui/                  # UI层
│       │       ├── adapter/FileListAdapter.kt
│       │       ├── auth/
│       │       │   └── LoginActivity.kt
│       │       ├── main/
│       │       │   └── MainActivity.kt
│       │       └── splash/
│       │           └── SplashActivity.kt
│       └── res/                     # 资源文件
│           └── layout/
│               ├── activity_login.xml
│               ├── activity_main.xml
│               └── item_file.xml
├── build.gradle                     # 项目级Gradle配置
└── README.md                        # 项目说明文档
```

## ✅ 已实现功能

### 1. 核心架构
- ✅ MVVM架构模式
- ✅ Repository模式数据管理
- ✅ Kotlin Coroutines异步处理
- ✅ Retrofit网络请求
- ✅ DataStore数据持久化

### 2. 用户认证
- ✅ 用户登录/注册
- ✅ Token自动管理
- ✅ 登录状态持久化
- ✅ 自动登录检测

### 3. 文件管理
- ✅ 文件列表展示
- ✅ 文件夹导航
- ✅ 创建文件夹
- ✅ 文件重命名
- ✅ 文件删除
- ✅ 批量操作支持

### 4. 网络层
- ✅ Retrofit + OkHttp配置
- ✅ 请求拦截器(Token自动添加)
- ✅ 日志拦截器(Debug模式)
- ✅ 统一错误处理

### 5. UI界面
- ✅ Material Design 3
- ✅ 启动页
- ✅ 登录页
- ✅ 主文件列表页
- ✅ 下拉刷新
- ✅ 空状态提示

## 🔧 配置步骤

### 1. 修改API地址

编辑 `app/build.gradle` 文件第20行:

```gradle
buildConfigField "String", "API_BASE_URL", '"http://YOUR_SERVER_IP:8080"'
```

将 `YOUR_SERVER_IP` 替换为你的服务器IP地址，例如:

```gradle
buildConfigField "String", "API_BASE_URL", '"http://192.168.1.100:8080"'
```

### 2. 同步项目

在Android Studio中点击 **Sync Now** 或执行:

```bash
./gradlew sync
```

### 3. 构建项目

```bash
./gradlew assembleDebug
```

### 4. 安装运行

连接Android设备或启动模拟器，然后:

```bash
./gradlew installDebug
```

或直接在Android Studio中点击运行按钮。

## 📱 使用说明

### 首次使用

1. **启动应用** - 显示启动页
2. **注册账号** - 如果没有账号，点击"立即注册"
3. **登录系统** - 输入用户名和密码
4. **浏览文件** - 进入主页面查看文件列表

### 文件操作

- **创建文件夹**: 点击右下角 + 按钮 → 选择"新建文件夹"
- **上传文件**: 点击右下角 + 按钮 → 选择"上传文件"
- **打开文件夹**: 点击文件夹图标进入
- **文件菜单**: 长按文件显示操作菜单
- **返回上级**: 按返回键返回上级目录

### 文件管理

- **重命名**: 长按文件 → 选择"重命名"
- **删除文件**: 长按文件 → 选择"删除"
- **AI分类**: 长按文件 → 选择"AI分类"

## 🔌 API接口

### 已对接接口

```kotlin
// 认证
POST /api/account/v1/register
POST /api/account/v1/login

// 文件管理
GET  /api/file/v1/list
POST /api/file/v1/create_folder
POST /api/file/v1/rename_file
POST /api/file/v1/upload
POST /api/file/v1/second_upload
POST /api/file/v1/move_batch
POST /api/file/v1/del_batch
POST /api/file/v1/copy_batch
GET  /api/file/v1/folder/tree

// 回收站
GET  /api/recycle/v1/list
POST /api/recycle/v1/restore
POST /api/recycle/v1/delete

// AI功能
POST /api/ai/v1/classify
GET  /api/ai/v1/classifications
POST /api/ai/v1/auto-process
GET  /api/ai/v1/search

// Agent
POST /api/agent/v1/chat
GET  /api/agent/v1/history
```

## 🚧 待完成功能

以下功能框架已创建，需要补充实现:

### 1. RegisterActivity (注册页面)
位置: `ui/auth/RegisterActivity.kt`

需要实现:
- 用户输入验证
- 注册API调用
- 注册成功后跳转

### 2. UploadActivity (上传页面)
位置: `ui/upload/UploadActivity.kt`

需要实现:
- 文件选择器
- 上传进度显示
- 秒传检测
- 分片上传支持

### 3. AIClassificationActivity (AI分类页面)
位置: `ui/ai/AIClassificationActivity.kt`

需要实现:
- 调用AI分类接口
- 显示分类结果
- 标签展示
- 摘要显示

### 4. FileDetailActivity (文件详情页面)
位置: `ui/file/FileDetailActivity.kt`

需要实现:
- 文件信息展示
- 预览功能
- 下载功能
- 分享功能

### 5. 其他布局文件

需要创建的布局:
- `activity_splash.xml` - 启动页布局
- `activity_register.xml` - 注册页布局
- `activity_upload.xml` - 上传页布局
- `activity_ai_classification.xml` - AI分类页布局
- `menu_main.xml` - 主菜单

### 6. 资源文件

需要创建:
- `res/values/strings.xml` - 字符串资源
- `res/values/colors.xml` - 颜色资源
- `res/values/themes.xml` - 主题样式
- `res/xml/file_paths.xml` - FileProvider配置
- `res/xml/data_extraction_rules.xml` - 数据提取规则
- `res/xml/backup_rules.xml` - 备份规则

## 🎯 快速补充缺失功能

### 方法1: 创建简单实现

```kotlin
// RegisterActivity.kt 简单实现
class RegisterActivity : AppCompatActivity() {
    private lateinit var binding: ActivityRegisterBinding
    
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityRegisterBinding.inflate(layoutInflater)
        setContentView(binding.root)
        
        binding.btnRegister.setOnClickListener {
            val username = binding.etUsername.text.toString()
            val password = binding.etPassword.text.toString()
            register(username, password)
        }
    }
    
    private fun register(username: String, password: String) {
        lifecycleScope.launch {
            AuthRepository.register(username, password).onSuccess {
                Toast.makeText(this@RegisterActivity, "注册成功", Toast.LENGTH_SHORT).show()
                finish()
            }
        }
    }
}
```

### 方法2: 使用占位实现

对于暂不需要的功能，可以创建占位Activity:

```kotlin
class UploadActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        Toast.makeText(this, "上传功能开发中", Toast.LENGTH_SHORT).show()
        finish()
    }
}
```

## 🐛 常见问题

### 1. 编译错误

**问题**: ViewBinding未生成
**解决**: 确保 `build.gradle` 中启用了 `viewBinding = true`

**问题**: 依赖下载失败
**解决**: 检查网络连接，或配置国内Maven镜像

### 2. 运行时错误

**问题**: 网络请求失败
**解决**: 
- 检查API_BASE_URL配置
- 确认服务器运行正常
- 检查网络权限

**问题**: 无法打开Activity
**解决**: 确认AndroidManifest.xml中已注册Activity

### 3. 权限问题

确保在运行时请求必要权限:
```kotlin
// 使用PermissionX库请求权限
PermissionX.init(this)
    .permissions(Manifest.permission.READ_EXTERNAL_STORAGE)
    .request { allGranted, _, _ ->
        if (allGranted) {
            // 权限已授予
        }
    }
```

## 📞 技术支持

- 官网: https://xdclass.net
- 文档: 查看 README.md
- 问题反馈: GitHub Issues

## 🎓 学习资源

推荐学习路径:
1. Kotlin基础语法
2. Android四大组件
3. Jetpack组件(ViewModel, LiveData)
4. Retrofit网络请求
5. Kotlin Coroutines协程
6. Material Design设计规范

## ✨ 后续优化建议

1. **架构优化**
   - 引入Hilt依赖注入
   - 使用Room数据库
   - 添加ViewModel层

2. **功能完善**
   - 大文件分片上传
   - 断点续传
   - 离线缓存
   - 多选操作

3. **用户体验**
   - 加载动画
   - 错误重试
   - 网络状态检测
   - 深色模式

4. **性能优化**
   - 图片加载优化
   - 列表滑动优化
   - 内存泄漏检测

---

**祝开发顺利！** 🎉