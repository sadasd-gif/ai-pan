# Agent智能体快速启动指南 🚀

## 快速开始（5分钟）

### 1. 安装依赖

```bash
# 进入AI服务目录
cd ai-service

# 安装Python依赖（包含LangChain）
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑.env文件，配置必要参数
# 至少需要配置：
# - DASHSCOPE_API_KEY (通义千问API密钥)
# - REDIS_HOST (Redis地址，默认localhost)
```

### 3. 初始化数据库

```bash
# 执行Agent扩展SQL
mysql -u root -p dcloud_aipan < ../dcloud-aipan-master/sql/agent_extension.sql
```

### 4. 启动服务

```bash
# 启动Python AI服务
python -m app.main

# 另开终端，启动Java后端
cd ../dcloud-aipan-master
mvn spring-boot:run
```

### 5. 测试Agent

```bash
# 运行测试脚本
cd ai-service
python test_agent.py
```

## 核心功能演示

### 功能1: 智能对话

```bash
# 使用curl测试
curl -X POST http://localhost:8080/api/agent/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "message": "帮我统计一下我有多少个文件",
    "session_id": "demo_session",
    "stream": false
  }'
```

**Agent会自动：**
1. 理解用户意图
2. 选择`file_statistics`工具
3. 执行统计操作
4. 返回结果

### 功能2: 文件搜索

```bash
curl -X POST http://localhost:8080/api/agent/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "message": "帮我找一下关于机器学习的文档",
    "session_id": "demo_session",
    "stream": false
  }'
```

**Agent会：**
1. 使用`file_search`工具
2. 基于向量检索搜索相关文件
3. 返回匹配的文档列表

### 功能3: 文件分析

```bash
curl -X POST http://localhost:8080/api/agent/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "message": "分析一下文件ID为123的文档内容",
    "session_id": "demo_session",
    "stream": false
  }'
```

**Agent会：**
1. 使用`file_analysis`工具
2. 提取文件内容
3. 生成摘要或关键词

### 功能4: 多步骤任务

```bash
curl -X POST http://localhost:8080/api/agent/v1/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "message": "先统计我的文件数量，然后找出最近的项目文档",
    "session_id": "demo_session",
    "stream": false
  }'
```

**Agent会：**
1. 分解任务为多个步骤
2. 依次调用`file_statistics`和`file_search`
3. 整合结果返回

## 可用工具列表

### 1. file_search - 文件搜索
**用途**: 搜索用户的文件内容  
**触发词**: "找"、"搜索"、"查找"  
**示例**: "帮我找一下关于XX的文件"

### 2. file_analysis - 文件分析
**用途**: 分析文件内容，生成摘要或关键词  
**触发词**: "分析"、"总结"、"摘要"  
**示例**: "分析一下这个文件"

### 3. file_compare - 文件对比
**用途**: 比较两个文件的异同  
**触发词**: "比较"、"对比"、"差异"  
**示例**: "比较文件A和文件B"

### 4. file_statistics - 文件统计
**用途**: 统计文件数量、分类等信息  
**触发词**: "统计"、"多少"、"数量"  
**示例**: "我有多少个文件"

### 5. question_answer - 问答
**用途**: 基于文档内容回答问题  
**触发词**: 具体问题  
**示例**: "XX文档中提到了什么"

## 会话管理

### 创建新会话
每次对话使用唯一的`session_id`，Agent会自动维护对话上下文。

### 查看会话历史
```bash
curl -X GET "http://localhost:8080/api/agent/v1/session/history?sessionId=demo_session&limit=20" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 清除会话
```bash
curl -X DELETE "http://localhost:8080/api/agent/v1/session/clear?sessionId=demo_session" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 列出所有会话
```bash
curl -X GET "http://localhost:8080/api/agent/v1/session/list" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 记忆管理

### 保存重要信息到长期记忆
```bash
curl -X POST http://localhost:8080/api/agent/v1/memory/save \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "session_id": "demo_session",
    "summary": "讨论了项目文档管理",
    "key_points": ["文档分类", "标签管理", "搜索优化"]
  }'
```

### 获取长期记忆
```bash
curl -X GET "http://localhost:8080/api/agent/v1/memory/long-term?limit=5" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 搜索记忆
```bash
curl -X GET "http://localhost:8080/api/agent/v1/memory/search?query=项目&limit=3" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 流式对话

使用Server-Sent Events (SSE)实现流式响应：

```javascript
// 前端示例代码
const eventSource = new EventSource(
  '/api/agent/v1/chat/stream',
  {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': 'Bearer YOUR_TOKEN'
    },
    body: JSON.stringify({
      message: '帮我分析文件',
      session_id: 'demo_session'
    })
  }
);

eventSource.onmessage = (event) => {
  const data = JSON.parse(event.data);
  
  if (data.type === 'content') {
    // 显示内容片段
    console.log(data.content);
  } else if (data.type === 'done') {
    // 完成
    console.log('工具使用:', data.tools_used);
    eventSource.close();
  } else if (data.type === 'error') {
    // 错误
    console.error(data.error);
    eventSource.close();
  }
};
```

## 任务执行

### 执行单个任务（无会话上下文）
```bash
curl -X POST http://localhost:8080/api/agent/v1/task/execute \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "task": "统计我的文件数量并按分类列出"
  }'
```

### 批量执行任务
```bash
curl -X POST http://localhost:8080/api/agent/v1/task/batch \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "tasks": [
      "统计文件数量",
      "列出最近的文档",
      "分析文件分类分布"
    ]
  }'
```

## 常见问题

### Q1: Agent无响应怎么办？
**A**: 检查以下几点：
1. LLM API配置是否正确（通义千问或OpenAI）
2. Redis服务是否运行
3. Milvus向量数据库是否正常
4. 查看日志中的错误信息

### Q2: 工具调用失败？
**A**: 可能原因：
1. 文件不存在或无权限
2. Milvus中没有该文件的向量数据
3. 工具参数格式错误
4. 查看`agent_tool_usage`表的错误记录

### Q3: 记忆丢失？
**A**: 检查：
1. Redis服务状态
2. 会话ID是否正确
3. 数据是否过期（默认24小时）

### Q4: 如何提高响应速度？
**A**: 优化建议：
1. 使用更快的LLM模型（如qwen-turbo）
2. 减少工具调用次数（优化提示词）
3. 启用Redis缓存
4. 限制会话历史长度

### Q5: 如何添加自定义工具？
**A**: 参考`AGENT_IMPLEMENTATION_GUIDE.md`中的"扩展开发"章节

## 性能指标

### 响应时间
- 简单对话: 1-3秒
- 单工具调用: 2-5秒
- 多步骤任务: 5-15秒
- 流式响应: 实时输出

### 资源消耗
- 内存: 约500MB (含模型)
- Redis: 每会话约1-5MB
- 数据库: 每消息约1KB

### 并发能力
- 推荐最大并发: 10个会话
- 单会话QPS: 1-2
- 工具调用超时: 30秒

## 监控和日志

### 查看Agent日志
```bash
# Python服务日志
tail -f ai-service/logs/ai-service.log

# Java服务日志
tail -f dcloud-aipan-master/logs/application.log
```

### 监控指标
```sql
-- 会话统计
SELECT COUNT(*) as session_count, 
       SUM(message_count) as total_messages
FROM agent_session 
WHERE status = 1;

-- 工具使用统计
SELECT tool_name, 
       COUNT(*) as usage_count,
       AVG(execution_time) as avg_time
FROM agent_tool_usage
GROUP BY tool_name;

-- 任务成功率
SELECT status, COUNT(*) as count
FROM agent_task
GROUP BY status;
```

## 下一步

1. **阅读完整文档**: `AGENT_IMPLEMENTATION_GUIDE.md`
2. **运行测试**: `python test_agent.py`
3. **自定义工具**: 添加业务特定的工具
4. **优化提示词**: 根据实际使用调整
5. **集成前端**: 实现对话界面

## 技术支持

- 📖 完整文档: `AGENT_IMPLEMENTATION_GUIDE.md`
- 🔧 架构设计: `AI_NETDISK_ARCHITECTURE.md`
- 🚀 实施指南: `AI_NETDISK_IMPLEMENTATION_GUIDE.md`
- 💾 数据库脚本: `sql/agent_extension.sql`

## 总结

Agent智能体提供了强大的对话式文件管理能力：

✅ **智能理解**: 自然语言交互  
✅ **自动执行**: 工具自动选择和调用  
✅ **上下文记忆**: 多轮对话支持  
✅ **流式响应**: 实时反馈  
✅ **可扩展**: 易于添加新工具  

开始使用Agent，让文件管理更智能！🎉