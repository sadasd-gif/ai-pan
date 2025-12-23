# AI-Powered Cloud Storage System (AI网盘系统)

一个集成了人工智能功能的现代化云存储系统，支持智能文件分类、语义搜索、文档问答和智能助手等功能。

## 🌟 主要特性

### 核心功能
- 📁 **文件管理**: 上传、下载、删除、重命名、移动文件和文件夹
- 🔄 **分片上传**: 支持大文件分片上传和断点续传
- 🗑️ **回收站**: 文件删除后进入回收站，支持恢复和永久删除
- 🔗 **文件分享**: 生成分享链接，支持提取码保护
- 💾 **多存储引擎**: 支持本地存储、MinIO、阿里云OSS

### AI 功能
- 🤖 **智能分类**: 自动识别和分类文档、图片、视频等文件类型
- 🔍 **语义搜索**: 基于内容的智能搜索，支持自然语言查询
- 📄 **文档问答**: 上传文档后可以直接提问，AI 会基于文档内容回答
- 🎯 **智能助手**: 集成 Agent 系统，支持复杂的文件操作和查询
- 🖼️ **图像识别**: OCR 文字识别和图像内容理解
- 📊 **混合搜索**: 结合关键词和语义的混合搜索引擎

## 🏗️ 技术架构

### 后端技术栈
- **Java**: Spring Boot 2.7.x
- **数据库**: MySQL 8.0
- **缓存**: Redis
- **对象存储**: MinIO / 阿里云 OSS
- **API文档**: Knife4j (Swagger)

### AI 服务技术栈
- **Python**: FastAPI
- **向量数据库**: Milvus 2.3+
- **嵌入模型**: BGE-M3 (多语言支持)
- **LLM**: 支持多种大语言模型
  - OpenAI GPT-4
  - Groq (Llama 3.1)
  - SiliconFlow (国内可用)
- **文档处理**: PyMuPDF, python-docx, openpyxl
- **图像处理**: Pillow, pytesseract (OCR)

### 前端技术栈
- **Android**: Kotlin + Jetpack Compose
- **小程序**: 支持微信小程序

## 📦 项目结构

```
.
├── dcloud-aipan-master/          # Java 后端服务
│   ├── src/main/java/            # Java 源代码
│   ├── src/main/resources/       # 配置文件
│   └── sql/                      # 数据库脚本
├── ai-service/                   # Python AI 服务
│   ├── app/                      # FastAPI 应用
│   │   ├── api/                  # API 路由
│   │   ├── services/             # 业务逻辑
│   │   └── models/               # 数据模型
│   └── requirements.txt          # Python 依赖
└── android-miniapp/              # Android 客户端
    └── app/src/                  # Android 源代码
```

## 🚀 快速开始

### 前置要求

#### 后端服务
- JDK 11+
- Maven 3.6+
- MySQL 8.0+
- Redis 6.0+
- MinIO (可选)

#### AI 服务
- Python 3.9+
- Docker & Docker Compose (用于 Milvus)
- CUDA (可选，用于 GPU 加速)

### 安装步骤

#### 1. 克隆项目
```bash
git clone https://github.com/sadasd-gif/ai-pan.git
cd ai-pan
```

#### 2. 数据库初始化
```bash
# 创建数据库
mysql -u root -p < dcloud-aipan-master/sql/init_database.sql

# 导入 AI 扩展表
mysql -u root -p < dcloud-aipan-master/sql/ai_extension.sql

# 导入 Agent 扩展表
mysql -u root -p < dcloud-aipan-master/sql/agent_extension.sql
```

#### 3. 配置后端服务
编辑 `dcloud-aipan-master/src/main/resources/application.yml`:
```yaml
spring:
  datasource:
    url: jdbc:mysql://localhost:3306/your_database
    username: your_username
    password: your_password
  redis:
    host: localhost
    port: 6379
```

#### 4. 启动 Milvus 向量数据库
```bash
cd ai-service
docker-compose -f docker-compose-milvus.yml up -d
```

#### 5. 配置 AI 服务
创建 `ai-service/.env` 文件:
```env
# LLM API 配置
OPENAI_API_KEY=your_openai_key
GROQ_API_KEY=your_groq_key

# Milvus 配置
MILVUS_HOST=localhost
MILVUS_PORT=19530

# Redis 配置
REDIS_HOST=localhost
REDIS_PORT=6379
```

#### 6. 安装 Python 依赖
```bash
cd ai-service
pip install -r requirements.txt
```

#### 7. 启动服务

**启动后端服务:**
```bash
cd dcloud-aipan-master
mvn spring-boot:run
```

**启动 AI 服务:**
```bash
cd ai-service
python -m uvicorn app.main:app --host 0.0.0.0 --port 8001
```

#### 8. 访问应用
- 后端 API: http://localhost:8080
- AI 服务 API: http://localhost:8001
- API 文档: http://localhost:8080/doc.html

## 📖 详细文档

- [完整安装指南](dcloud-aipan-master/SETUP_GUIDE.md)
- [AI 功能配置](AI_SETUP_COMPLETE_GUIDE.md)
- [Agent 实现指南](AGENT_IMPLEMENTATION_GUIDE.md)
- [Milvus 设置指南](MILVUS_SETUP.md)
- [Android 开发指南](android-miniapp/SETUP_GUIDE.md)

## 🔧 配置说明

### 存储引擎配置

系统支持三种存储引擎，在 `application.yml` 中配置:

```yaml
storage:
  engine: local  # local / minio / oss
  local:
    path: /data/upload
  minio:
    endpoint: http://localhost:9000
    accessKey: minioadmin
    secretKey: minioadmin
    bucket: aipan
  oss:
    endpoint: oss-cn-hangzhou.aliyuncs.com
    accessKeyId: your_key
    accessKeySecret: your_secret
    bucket: your_bucket
```

### AI 模型配置

在 `ai-service/app/config.py` 中配置:

```python
# 嵌入模型
EMBEDDING_MODEL = "BAAI/bge-m3"

# LLM 提供商
LLM_PROVIDER = "groq"  # openai / groq / siliconflow

# 模型名称
LLM_MODEL = "llama-3.1-70b-versatile"
```

## 🎯 核心功能演示

### 1. 智能文件分类
```bash
# 上传文件后自动分类
POST /api/file/upload
```

### 2. 语义搜索
```bash
# 使用自然语言搜索文件
POST /api/ai/search
{
  "query": "关于机器学习的文档",
  "topK": 10
}
```

### 3. 文档问答
```bash
# 基于文档内容提问
POST /api/ai/qa
{
  "fileId": 123,
  "question": "这个文档的主要内容是什么？"
}
```

### 4. 智能助手
```bash
# 使用 Agent 执行复杂任务
POST /api/agent/chat
{
  "message": "帮我找出所有关于项目计划的文档并总结",
  "sessionId": "session_123"
}
```

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

1. Fork 本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📝 开发计划

- [ ] 支持更多文件格式的智能处理
- [ ] 优化向量搜索性能
- [ ] 添加文件版本控制
- [ ] 实现协作编辑功能
- [ ] 移动端完整功能支持
- [ ] 多租户支持
- [ ] 文件加密存储

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

## 👥 作者

- GitHub: [@sadasd-gif](https://github.com/sadasd-gif)

## 🙏 致谢

- [Spring Boot](https://spring.io/projects/spring-boot)
- [FastAPI](https://fastapi.tiangolo.com/)
- [Milvus](https://milvus.io/)
- [BGE-M3](https://huggingface.co/BAAI/bge-m3)
- 所有开源贡献者

## 📞 联系方式

如有问题或建议，请通过以下方式联系:
- 提交 Issue: https://github.com/sadasd-gif/ai-pan/issues
- Email: [你的邮箱]

---

⭐ 如果这个项目对你有帮助，请给个 Star！