# Agent服务日志配置指南

## 📋 概述

已为Agent服务添加详细的日志输出，帮助调试和监控Agent的执行过程。

## 🔧 日志配置

### 当前配置（`app/main.py`）

```python
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),  # 默认INFO
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### 日志级别（`app/config.py`）

```python
LOG_LEVEL: str = "INFO"  # 可选: DEBUG, INFO, WARNING, ERROR
```

## 📊 日志输出内容

### 1. API层日志（`app/api/agent.py`）

**接收请求时：**
```
================================================================================
📨 [API] 接收到Agent对话请求
  用户ID: 1
  会话ID: session_123
  消息: 帮我找找工作文档
  流式: False
================================================================================
🔄 [API] 转发请求到Agent服务...
```

**完成响应时：**
```
✅ [API] Agent对话完成
  成功: True
  使用工具: ['file_search', 'file_analysis']
  迭代次数: 2
================================================================================
```

### 2. Agent服务层日志（`app/services/agent_service_simple.py`）

**开始处理：**
```
============================================================
🎯 开始Agent对话处理
用户ID: 1, 会话ID: session_123
用户消息: 帮我找找工作文档
============================================================
✅ 用户消息已记录到记忆
📜 获取到对话历史: 250字符
```

**每次迭代：**
```
============================================================
🔄 Agent迭代 1/5
============================================================
📝 构建的提示词长度: 1500字符
提示词预览:
你是一个智能文件管理助手...
🤖 正在调用LLM生成响应...
✅ LLM响应完成，长度: 350字符
LLM响应:
Thought: 用户想要找工作相关的文档
Action: file_search
Action Input: {"query": "工作文档", "account_id": 1}
📋 解析结果:
  - Thought: 用户想要找工作相关的文档
  - Action: file_search
  - Action Input: {'query': '工作文档', 'account_id': 1}
  - Final Answer: None
```

**工具执行：**
```
🔧 开始执行工具: file_search
工具描述: 搜索用户的文件内容...
工具输入参数: {
  "query": "工作文档",
  "account_id": 1,
  "top_k": 5
}
⚙️ 正在执行工具...
✅ 工具执行成功
工具返回结果:
[{"file_id": "123", "file_name": "项目方案.pdf", ...}]
📝 工具使用已记录到记忆
```

### 3. 工具层日志（`app/services/agent_tools.py`）

**FileSearchTool：**
```
🔍 [FileSearchTool] 开始搜索
  查询: 工作文档
  用户ID: 1
  返回数量: 5
  正在生成查询向量...
  ✅ 查询向量生成完成，维度: 1024
  正在执行向量检索...
  ✅ 找到 3 个相关文件
  文件1: 项目方案.pdf (相似度: 0.8756)
  文件2: 会议记录.docx (相似度: 0.8234)
  文件3: 技术文档.md (相似度: 0.7891)
🔍 [FileSearchTool] 搜索完成
```

**FileAnalysisTool：**
```
📊 [FileAnalysisTool] 开始分析
  文件ID: 123
  用户ID: 1
  分析类型: summary
  正在从Milvus获取文件内容...
  ✅ 获取到 5 个文件分块
  文件名: 项目方案.pdf
  内容长度: 8500字符
  正在调用LLM进行summary分析...
  ✅ LLM分析完成
📊 [FileAnalysisTool] 分析完成
```

### 4. LLM服务层日志（`app/services/llm_service.py`）

```
============================================================
🤖 [LLMService] 开始生成文本
  提供商: openai
  模型: llama-3.3-70b-versatile
  温度: 0.7
  最大tokens: 2000
  提示词长度: 1500字符
============================================================
  [OpenAI] 构建消息列表，共2条消息
  [OpenAI] 正在调用API...
  [OpenAI] API调用成功
  [OpenAI] 使用tokens: 350
✅ [LLMService] 文本生成完成，响应长度: 250字符
```

## 🎯 如何使用日志调试

### 1. 启动服务时查看日志

```bash
cd ai-service
python -m uvicorn app.main:app --reload
```

所有日志会实时输出到控制台。

### 2. 调整日志级别

在 `.env` 文件中设置：

```env
LOG_LEVEL=DEBUG  # 查看所有详细信息
LOG_LEVEL=INFO   # 查看关键步骤（推荐）
LOG_LEVEL=WARNING # 只看警告和错误
```

### 3. 日志文件输出（可选）

如需将日志保存到文件，修改 `app/main.py`：

```python
import logging
from logging.handlers import RotatingFileHandler

# 创建日志目录
os.makedirs("logs", exist_ok=True)

# 配置文件处理器
file_handler = RotatingFileHandler(
    'logs/agent.log',
    maxBytes=10*1024*1024,  # 10MB
    backupCount=5
)
file_handler.setFormatter(
    logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
)

# 配置根日志器
logger = logging.getLogger()
logger.setLevel(logging.INFO)
logger.addHandler(file_handler)
logger.addHandler(logging.StreamHandler())  # 同时输出到控制台
```

## 🔍 常见问题排查

### 问题1：看不到日志输出

**检查项：**
1. 确认 `LOG_LEVEL` 设置为 `INFO` 或 `DEBUG`
2. 确认服务正常启动
3. 检查是否有日志过滤器

### 问题2：日志太多，难以查看

**解决方案：**
1. 设置 `LOG_LEVEL=WARNING`，只看错误
2. 使用 `grep` 过滤特定内容：
   ```bash
   # 只看错误日志
   python -m uvicorn app.main:app --reload 2>&1 | grep "ERROR"
   
   # 只看Agent相关日志
   python -m uvicorn app.main:app --reload 2>&1 | grep "Agent"
   ```

### 问题3：需要查看完整的异常堆栈

所有异常都使用 `exc_info=True` 记录，会显示完整堆栈：

```python
logger.error(f"❌ 错误信息", exc_info=True)
```

## 📈 日志级别说明

| 级别 | 用途 | 示例 |
|------|------|------|
| DEBUG | 详细的调试信息 | 变量值、中间状态 |
| INFO | 关键步骤信息 | 开始处理、完成任务 |
| WARNING | 警告信息 | 未找到文件、参数缺失 |
| ERROR | 错误信息 | 调用失败、异常 |

## 🎨 日志图标说明

| 图标 | 含义 |
|------|------|
| 🎯 | 开始任务 |
| ✅ | 成功完成 |
| ❌ | 失败/错误 |
| ⚠️ | 警告 |
| 🔄 | 迭代/循环 |
| 🔧 | 工具执行 |
| 🤖 | LLM调用 |
| 📨 | API请求 |
| 🔍 | 搜索操作 |
| 📊 | 分析操作 |
| 📝 | 记录操作 |
| 📜 | 历史记录 |

## 💡 最佳实践

1. **开发阶段**：使用 `LOG_LEVEL=DEBUG`，查看所有细节
2. **测试阶段**：使用 `LOG_LEVEL=INFO`，关注关键流程
3. **生产环境**：使用 `LOG_LEVEL=WARNING`，只记录问题
4. **定期清理**：使用日志轮转，避免日志文件过大

## 📞 相关文件

- 主配置：`app/config.py`
- 日志初始化：`app/main.py`
- API日志：`app/api/agent.py`
- Agent服务日志：`app/services/agent_service_simple.py`
- 工具日志：`app/services/agent_tools.py`
- LLM日志：`app/services/llm_service.py`