# AI Netdisk Service

智能网盘AI服务 - 基于FastAPI + LangChain + Milvus的智能文档处理服务

## 📋 功能特性

- 🔍 **智能检索**: 基于Milvus向量数据库的语义搜索
- 💬 **智能问答**: 基于RAG的文档问答系统
- 📄 **文档处理**: 支持PDF、Word、Excel、图片等多种格式
- 🤖 **AI助手**: 集成LangChain的智能对话功能

## 🏗️ 项目结构

```
ai-service/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI主应用
│   ├── config.py            # 配置管理
│   ├── api/                 # API路由
│   │   ├── __init__.py
│   │   ├── document.py      # 文档处理API
│   │   ├── chat.py          # 对话API
│   │   └── search.py        # 检索API
│   ├── services/            # 业务逻辑
│   │   ├── __init__.py
│   │   ├── milvus_service.py      # Milvus服务
│   │   ├── embedding_service.py   # Embedding服务
│   │   ├── document_processor.py  # 文档处理
│   │   └── rag_engine.py          # RAG引擎
│   ├── models/              # 数据模型
│   │   ├── __init__.py
│   │   └── schemas.py       # Pydantic模型
│   └── utils/               # 工具函数
│       ├── __init__.py
│       └── text_splitter.py # 文本分割
├── requirements.txt         # Python依赖
├── .env.example            # 环境变量示例
└── README.md               # 项目说明
```

## 🚀 快速开始

### 1. 安装依赖

```bash
cd ai-service
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑.env文件，配置你的API密钥等信息
```

### 3. 启动服务

```bash
# 开发模式
python -m app.main

# 或使用uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. 访问API文档

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 📝 环境变量说明

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| MILVUS_HOST | Milvus服务地址 | localhost |
| MILVUS_PORT | Milvus端口 | 19530 |
| OPENAI_API_KEY | OpenAI API密钥 | - |
| EMBEDDING_MODEL | Embedding模型 | BAAI/bge-large-zh-v1.5 |

## 🔧 开发指南

### 添加新的API端点

1. 在 `app/api/` 下创建新的路由文件
2. 在 `app/main.py` 中注册路由
3. 在 `app/services/` 中实现业务逻辑

### 测试

```bash
# 运行测试
pytest

# 代码格式化
black app/
```

## 📚 技术栈

- **FastAPI**: 现代化的Python Web框架
- **Milvus**: 开源向量数据库
- **LangChain**: LLM应用开发框架
- **Sentence Transformers**: 文本Embedding模型

## 🤝 与Spring Boot集成

AI服务通过HTTP API与Spring Boot后端通信：

- Spring Boot调用AI服务的REST API
- AI服务处理完成后返回结果
- 支持同步和异步调用模式

## 📄 License

MIT License