# Agent智能体实现指南 🤖

## 概述

基于LangChain框架实现的ReAct模式智能体，支持多轮对话、工具调用、记忆管理等功能。

## 架构设计

```
┌─────────────────────────────────────────────────────────────┐
│                      前端用户界面                              │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                  Java后端 (Spring Boot)                       │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  AgentController - REST API接口                       │   │
│  │  - /api/agent/v1/chat (对话)                          │   │
│  │  - /api/agent/v1/task/execute (任务执行)              │   │
│  │  - /api/agent/v1/session/* (会话管理)                 │   │
│  │  - /api/agent/v1/memory/* (记忆管理)                  │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────┬───────────────────────────────────────┘
                      │ HTTP/WebClient
                      ▼
┌─────────────────────────────────────────────────────────────┐
│              Python AI服务 (FastAPI)                          │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Agent API (/agent/*)                                 │   │
│  └──────────────────┬───────────────────────────────────┘   │
│                     │                                         │
│  ┌──────────────────▼───────────────────────────────────┐   │
│  │  AgentService - ReAct执行引擎                         │   │
│  │  - LangChain Agent框架                                │   │
│  │  - ReAct提示词模板                                     │   │
│  │  - 工具调用协调                                        │   │
│  └──────────────────┬───────────────────────────────────┘   │
│                     │                                         │
│  ┌──────────────────▼───────────────────────────────────┐   │
│  │  Agent Tools - 工具链                                 │   │
│  │  ├─ FileSearchTool (文件搜索)                         │   │
│  │  ├─ FileAnalysisTool (文件分析)                       │   │
│  │  ├─ FileCompareTool (文件对比)                        │   │
│  │  ├─ FileStatisticsTool (文件统计)                     │   │
│  │  └─ QuestionAnswerTool (问答)                         │   │
│  └──────────────────┬───────────────────────────────────┘   │
│                     │                                         │
│  ┌──────────────────▼───────────────────────────────────┐   │
│  │  AgentMemory - 记忆管理                               │   │
│  │  ├─ 短期记忆 (会话级别, Redis)                        │   │
│  │  ├─ 长期记忆 (跨会话, Redis/MySQL)                    │   │
│  │  └─ 工具使用记录                                       │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│              外部服务                                          │
│  ├─ Milvus (向量检索)                                        │
│  ├─ Redis (会话缓存)                                         │
│  ├─ MySQL (持久化存储)                                       │
│  └─ LLM (通义千问/OpenAI)                                    │
└─────────────────────────────────────────────────────────────┘
```

## 核心组件

### 1. Agent执行引擎 (agent_service.py)

**ReAct模式实现**：
- **Re**asoning (推理): Agent分析用户意图
- **Act**ion (行动): 选择并执行工具
- **Observation (观察): 获取工具执行结果
- 循环迭代直到得出最终答案

**关键特性**：
- 基于LangChain的Agent框架
- 支持同步和流式对话
- 自动工具选择和调用
- 错误处理和重试机制
- 最大迭代次数限制(5次)

### 2. 工具链 (agent_tools.py)

#### 2.1 FileSearchTool - 文件搜索
```python
输入: query (搜索文本), account_id, top_k
功能: 基于向量检索搜索用户文件
输出: 相关文件列表及内容片段
```

#### 2.2 FileAnalysisTool - 文件分析
```python
输入: file_id, account_id, analysis_type
功能: 分析文件内容
类型: summary(摘要), keywords(关键词), sentiment(情感)
输出: 分析结果
```

#### 2.3 FileCompareTool - 文件对比
```python
输入: file_id1, file_id2, account_id
功能: 比较两个文件的异同
输出: 相似点和差异点
```

#### 2.4 FileStatisticsTool - 文件统计
```python
输入: account_id, stat_type
功能: 统计用户文件信息
类型: count(数量), category(分类), size(大小)
输出: 统计结果
```

#### 2.5 QuestionAnswerTool - 问答
```python
输入: question, account_id, file_ids (可选)
功能: 基于文档内容回答问题
输出: 答案
```

### 3. 记忆管理 (agent_memory.py)

#### 3.1 短期记忆 (会话级别)
- **存储**: Redis + 内存
- **生命周期**: 24小时
- **内容**: 对话历史、工具调用记录
- **用途**: 维持对话上下文

#### 3.2 长期记忆 (跨会话)
- **存储**: Redis有序集合
- **容量**: 最近100条
- **内容**: 会话摘要、关键要点
- **用途**: 跨会话信息检索

#### 3.3 记忆操作
```python
# 添加消息
add_message(account_id, session_id, role, content, metadata)

# 获取会话历史
get_session_messages(account_id, session_id, limit=10)

# 保存长期记忆
save_to_long_term(account_id, session_id, summary, key_points)

# 搜索记忆
search_memory(account_id, query, limit=3)
```

## API接口

### Python后端 (FastAPI)

#### 1. 对话接口
```http
POST /agent/chat
Content-Type: application/json

{
  "message": "帮我找一下关于项目的文档",
  "session_id": "session_123",
  "account_id": 1,
  "stream": false
}
```

#### 2. 流式对话
```http
POST /agent/chat/stream
Content-Type: application/json

{
  "message": "总结一下这个文件",
  "session_id": "session_123",
  "account_id": 1
}

Response: text/event-stream
data: {"type":"content","content":"这个文件..."}
data: {"type":"done","tools_used":[...]}
```

#### 3. 任务执行
```http
POST /agent/task/execute
Content-Type: application/json

{
  "task": "统计我的文件数量",
  "account_id": 1,
  "context": {}
}
```

#### 4. 会话管理
```http
# 获取历史
GET /agent/session/history?session_id=xxx&account_id=1&limit=20

# 清除会话
DELETE /agent/session/clear
{
  "session_id": "session_123",
  "account_id": 1
}

# 列出会话
GET /agent/session/list?account_id=1

# 获取摘要
GET /agent/session/summary?session_id=xxx&account_id=1
```

#### 5. 记忆管理
```http
# 保存长期记忆
POST /agent/memory/save
{
  "account_id": 1,
  "session_id": "session_123",
  "summary": "讨论了项目文档管理",
  "key_points": ["文档分类", "标签管理"]
}

# 获取长期记忆
GET /agent/memory/long-term?account_id=1&limit=5

# 搜索记忆
GET /agent/memory/search?account_id=1&query=项目&limit=3
```

### Java后端 (Spring Boot)

所有接口前缀: `/api/agent/v1`

与Python后端接口对应，Java后端作为代理层，负责：
- 用户认证和授权
- 请求转发到Python AI服务
- 响应格式统一处理
- 日志记录

## 使用示例

### 示例1: 文件搜索对话

```
用户: 帮我找一下关于机器学习的文档

Agent思考过程:
1. Thought: 用户想搜索机器学习相关文档，我应该使用file_search工具
2. Action: file_search
3. Action Input: {"query": "机器学习", "account_id": 1, "top_k": 5}
4. Observation: 找到3个相关文件...
5. Thought: 我现在知道结果了
6. Final Answer: 我找到了3个关于机器学习的文档：
   - ML基础教程.pdf
   - 深度学习实战.docx
   - 神经网络原理.md
```

### 示例2: 文件分析

```
用户: 这个报告讲了什么？文件ID是123

Agent思考过程:
1. Thought: 用户想了解文件内容，使用file_analysis工具生成摘要
2. Action: file_analysis
3. Action Input: {"file_id": "123", "account_id": 1, "analysis_type": "summary"}
4. Observation: 文件: 年度报告.pdf, 分析结果: 这是一份2024年度...
5. Final Answer: 这份报告主要讲述了...
```

### 示例3: 多步骤任务

```
用户: 帮我统计文件数量，然后找出最近的项目文档

Agent思考过程:
1. Thought: 需要先统计文件数量
2. Action: file_statistics
3. Action Input: {"account_id": 1, "stat_type": "count"}
4. Observation: 您共有 45 个文件
5. Thought: 现在需要搜索项目文档
6. Action: file_search
7. Action Input: {"query": "项目", "account_id": 1, "top_k": 5}
8. Observation: 找到5个项目相关文档...
9. Final Answer: 您共有45个文件。最近的项目文档包括：...
```

## 配置说明

### Python配置 (config.py)

```python
# LangChain Agent配置
LLM_PROVIDER: str = "qwen"  # qwen或openai
QWEN_MODEL: str = "qwen-plus"
OPENAI_MODEL: str = "gpt-3.5-turbo"

# Redis配置 (记忆存储)
REDIS_HOST: str = "localhost"
REDIS_PORT: int = 6379
REDIS_DB: int = 0
```

### Java配置 (application.yml)

```yaml
ai:
  service:
    url: http://localhost:8000  # Python AI服务地址
```

## 数据库表结构

### 1. agent_session - 会话表
```sql
- id: 会话ID
- session_id: 会话唯一标识
- account_id: 用户ID
- title: 会话标题
- message_count: 消息数量
- last_message: 最后一条消息
- last_time: 最后活动时间
- status: 状态(活跃/归档)
```

### 2. agent_message - 消息表
```sql
- id: 消息ID
- session_id: 会话ID
- account_id: 用户ID
- role: 角色(user/assistant/system)
- content: 消息内容
- metadata: 元数据(JSON)
```

### 3. agent_memory - 长期记忆表
```sql
- id: 记忆ID
- account_id: 用户ID
- session_id: 来源会话ID
- summary: 记忆摘要
- key_points: 关键要点(JSON)
- importance: 重要性(1-10)
- access_count: 访问次数
```

### 4. agent_tool_usage - 工具使用记录表
```sql
- id: 记录ID
- session_id: 会话ID
- account_id: 用户ID
- tool_name: 工具名称
- tool_input: 工具输入(JSON)
- tool_output: 工具输出
- success: 是否成功
- execution_time: 执行时间(毫秒)
```

### 5. agent_task - 任务执行记录表
```sql
- id: 任务ID
- task_id: 任务唯一标识
- account_id: 用户ID
- task_description: 任务描述
- task_type: 任务类型(single/batch)
- status: 状态(pending/running/completed/failed)
- result: 执行结果
- steps: 执行步骤数
- tools_used: 使用的工具列表(JSON)
```

## 部署步骤

### 1. 安装依赖

```bash
# Python依赖
cd ai-service
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
# ai-service/.env
DASHSCOPE_API_KEY=your_qwen_api_key
REDIS_HOST=localhost
REDIS_PORT=6379
```

### 3. 初始化数据库

```bash
# 执行SQL脚本
mysql -u root -p dcloud_aipan < sql/agent_extension.sql
```

### 4. 启动服务

```bash
# 启动Python AI服务
cd ai-service
python -m app.main

# 启动Java后端
cd dcloud-aipan-master
mvn spring-boot:run
```

### 5. 测试Agent

```bash
# 测试对话接口
curl -X POST http://localhost:8080/api/agent/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "message": "帮我统计文件数量",
    "session_id": "test_session",
    "stream": false
  }'
```

## 性能优化

### 1. 缓存策略
- Redis缓存会话历史(24小时)
- 长期记忆使用有序集合(最近100条)
- 工具结果缓存(可选)

### 2. 并发控制
- Agent执行使用线程池
- 最大并发数限制
- 超时控制(2-10分钟)

### 3. 资源限制
- 最大迭代次数: 5次
- 单次对话超时: 2分钟
- 批量任务超时: 10分钟
- 会话历史限制: 最近20条

## 监控指标

### 1. 业务指标
- 会话数量
- 消息数量
- 工具调用次数
- 任务成功率

### 2. 性能指标
- 响应时间
- 工具执行时间
- Agent迭代次数
- 错误率

### 3. 资源指标
- Redis内存使用
- 数据库连接数
- LLM API调用量
- 并发会话数

## 故障排查

### 1. Agent无响应
- 检查LLM API配置
- 检查Redis连接
- 查看日志中的错误信息
- 验证工具是否正常工作

### 2. 工具调用失败
- 检查Milvus连接
- 验证用户权限
- 检查文件是否存在
- 查看工具执行日志

### 3. 记忆丢失
- 检查Redis服务状态
- 验证会话ID是否正确
- 检查数据过期时间
- 查看数据库记录

## 最佳实践

### 1. 会话管理
- 使用有意义的session_id
- 定期清理过期会话
- 重要对话保存到长期记忆

### 2. 工具设计
- 工具功能单一明确
- 输入参数验证
- 错误处理完善
- 输出格式统一

### 3. 提示词优化
- 清晰的工具描述
- 明确的输入输出格式
- 提供使用示例
- 错误处理指导

## 扩展开发

### 添加新工具

1. 在`agent_tools.py`中定义工具类:
```python
class NewTool(BaseTool):
    name: str = "new_tool"
    description: str = "工具描述"
    args_schema: type[BaseModel] = NewToolInput
    
    def _run(self, param1: str, param2: int) -> str:
        # 实现工具逻辑
        return result
```

2. 在`get_all_tools()`中注册:
```python
def get_all_tools() -> List[BaseTool]:
    return [
        FileSearchTool(),
        NewTool(),  # 添加新工具
        # ...
    ]
```

### 自定义记忆策略

继承`AgentMemory`类并重写方法:
```python
class CustomMemory(AgentMemory):
    def save_to_long_term(self, ...):
        # 自定义保存逻辑
        pass
```

## 总结

Agent智能体系统提供了：
- ✅ 基于LangChain的ReAct Agent框架
- ✅ 5个核心工具(搜索、分析、对比、统计、问答)
- ✅ 完整的记忆管理(短期+长期)
- ✅ 多轮对话支持
- ✅ 流式响应
- ✅ 任务执行引擎
- ✅ 完整的API接口
- ✅ 数据库持久化

可以根据实际需求扩展更多工具和功能！