# Agent API 路径问题诊断和修复指南

## 问题描述
错误: `404 Not Found from POST http://localhost:8000/agent/chat`

## 路径配置验证

### Python端 (ai-service)
- **配置文件**: `ai-service/app/api/agent.py`
- **路由前缀**: `APIRouter(prefix="/api/agent")`
- **完整路径**: `/api/agent/chat` ✅

### Java端 (dcloud-aipan-master)
- **配置文件**: `dcloud-aipan-master/src/main/java/net/xdclass/service/impl/AIServiceImpl.java`
- **Base URL**: `http://localhost:8000`
- **URI**: `/api/agent/chat`
- **完整URL**: `http://localhost:8000/api/agent/chat` ✅

### 其他API对比
- Classification: `/api/classification/classify` ✅
- Search: `/api/search` ✅
- Agent: `/api/agent/chat` ✅

**结论**: 代码配置都是正确的！

## 问题根源

错误显示的路径是 `/agent/chat` (缺少 `/api` 前缀)，可能原因：

### 1. Python服务未重启 (最可能)
旧代码可能使用了 `prefix="/agent"` 而不是 `prefix="/api/agent"`

### 2. 代理或网关问题
中间有nginx或其他代理修改了路径

## 修复步骤

### 步骤1: 重启Python服务

```bash
# 停止旧服务 (Ctrl+C 或关闭终端)

# 启动新服务
cd ai-service
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

或使用启动脚本:
```bash
cd ai-service
start.bat
```

### 步骤2: 验证路由

访问Swagger文档确认路径:
```
http://localhost:8000/docs
```

在文档中查找 **"Agent智能体"** 部分，确认路径是:
- ✅ `/api/agent/chat`
- ❌ `/agent/chat`

### 步骤3: 测试API

使用curl或Postman测试:
```bash
curl -X POST http://localhost:8000/api/agent/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "你好",
    "session_id": "test",
    "account_id": 1,
    "stream": false
  }'
```

### 步骤4: 重新编译Java服务

```bash
cd dcloud-aipan-master
mvn clean compile
```

然后重启Java服务

## 验证清单

- [ ] Python服务已重启
- [ ] Swagger文档显示 `/api/agent/chat`
- [ ] curl测试返回正常响应
- [ ] Java服务已重新编译
- [ ] Java服务已重启
- [ ] 前端可以正常调用

## 快速测试命令

### 测试Python服务健康
```bash
curl http://localhost:8000/health
```

预期响应:
```json
{
  "status": "healthy",
  "milvus": "connected",
  "embedding": "loaded",
  "llm": "openai",
  "agent": "ready",
  "tools_count": X
}
```

### 测试Agent健康
```bash
curl http://localhost:8000/api/agent/health
```

预期响应:
```json
{
  "status": "healthy",
  "service": "Agent",
  "tools_count": X
}
```

### 查看所有可用工具
```bash
curl http://localhost:8000/api/agent/tools
```

## 如果问题仍未解决

### 检查端口占用
```bash
# Windows
netstat -ano | findstr :8000

# 如果端口被占用，结束进程
taskkill /PID <PID> /F
```

### 检查防火墙
确保8000端口未被防火墙阻止

### 检查日志
查看Python服务启动日志，确认路由注册:
```
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 清除缓存
```bash
# 删除Python缓存
cd ai-service
find . -type d -name __pycache__ -exec rm -rf {} +

# 删除.pyc文件
find . -name "*.pyc" -delete
```

## 总结

**最可能的原因**: Python服务没有重启，还在使用旧的路由配置

**解决方案**: 重启Python服务，然后重启Java服务

**验证方法**: 访问 http://localhost:8000/docs 查看Swagger文档