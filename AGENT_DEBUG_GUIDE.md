# 🔍 Agent调用问题排查指南

## ✅ 已确认的情况

1. ✅ **Python AI服务正常运行** (端口8000)
2. ✅ **Java后端正常运行** (端口9090)  
3. ✅ **Python Agent Chat接口可以直接调用成功**

## ❌ 问题分析

### 调用链路
```
前端 (Vue)  →  Java后端 (Spring Boot)  →  Python AI服务 (FastAPI)
   ↓                    ↓                           ↓
/api/agent/v1/chat → AgentController.chat() → http://localhost:8000/api/agent/chat
```

### 可能的问题点

1. **前端未传递account_id** ⚠️ (已修复)
2. **Java调用Python时失败但未记录日志**
3. **响应数据格式不匹配**
4. **网络请求超时**

## 🔧 已应用的修复

### 1. 前端代码修复 (dcloud-aipan-web/src/views/Agent.vue)

**修改内容:**
- ✅ 添加了从 userStore 获取用户信息
- ✅ 在请求中明确传递 `account_id`
- ✅ 添加了详细的 console.log 调试日志
- ✅ 在 onMounted 时预加载用户信息

**关键代码:**
```javascript
// 在sendMessage中添加
if (!userStore.userInfo) {
  await userStore.fetchUserInfo()
}

const response = await agentChat({
  message: messageText,
  session_id: sessionId.value,
  account_id: userStore.userInfo.id,  // ⚠️ 关键：添加account_id
  stream: false
})
```

## 📋 进一步排查步骤

### 步骤1: 检查前端网络请求

1. 打开浏览器 (Chrome/Edge)
2. 按 F12 打开开发者工具
3. 进入 Network (网络) 标签
4. 进入AI助手页面，发送一条消息
5. 查找 `agent/v1/chat` 请求

**检查项：**
- ✅ Request URL: `http://localhost:9090/api/agent/v1/chat`
- ✅ Request Method: `POST`
- ✅ Status Code: 应该是 `200`
- ✅ Request Payload: 应该包含 `message`, `session_id`, `account_id`
- ✅ Response: 检查返回的数据

**如果返回401:** 用户未登录，Token失效
**如果返回500:** Java后端或Python服务错误
**如果请求被取消:** 可能超时

### 步骤2: 检查Java后端日志

**查找以下日志关键词：**
```
💬 Agent对话: 用户=
📨 发送Agent对话请求:
❌ Agent对话失败:
```

**如果看到 "发送Agent对话请求" 但没有 "Agent对话成功":**
→ Java调用Python时失败

**常见错误:**
- `Connection refused`: Python服务未启动或端口错误
- `Timeout`: 请求超时（默认2分钟）
- `404 Not Found`: Python端点路径错误

### 步骤3: 检查Python日志

**查找以下日志关键词：**
```
📨 [API] 接收到Agent对话请求
✅ [API] Agent对话完成
❌ [API] Agent对话失败
```

**如果Python完全没有日志:**
→ Java没有调用到Python

### 步骤4: 检查配置

#### Java配置 (application-dev.yml)
```yaml
ai:
  service:
    url: http://localhost:8000  # ⚠️ 确认端口是8000
    timeout: 300000
```

#### Python配置 (ai-service/app/config.py)
```python
HOST: str = "0.0.0.0"
PORT: int = 8000  # ⚠️ 确认端口
```

## 🧪 手动测试

### 测试1: 直接调用Python (PowerShell)
```powershell
$body = '{"message":"测试","session_id":"test","account_id":1,"stream":false}'
Invoke-WebRequest -Uri "http://localhost:8000/api/agent/chat" -Method POST -Body $body -ContentType "application/json"
```
**预期结果:** 返回200，有success=true的JSON

### 测试2: 通过Java调用 (需要Token)
```powershell
# 先登录获取token
$loginBody = '{"username":"your_username","password":"your_password"}'
$loginResp = Invoke-WebRequest -Uri "http://localhost:9090/api/account/login" -Method POST -Body $loginBody -ContentType "application/json"
$token = ($loginResp.Content | ConvertFrom-Json).data.token

# 调用Agent
$headers = @{"token" = $token}
$body = '{"message":"测试","session_id":"test"}'
Invoke-WebRequest -Uri "http://localhost:9090/api/agent/v1/chat" -Method POST -Body $body -ContentType "application/json" -Headers $headers
```

## 🐛 常见问题解决

### 问题1: 前端报错 "用户未登录"
**原因:** Token失效或未登录  
**解决:** 重新登录

### 问题2: Java日志显示 "Connection refused"
**原因:** Python服务未启动  
**解决:**
```bash
cd ai-service
python -m app.main
```

### 问题3: 返回500错误
**原因:** Python代码执行错误  
**解决:** 查看Python控制台完整错误堆栈

### 问题4: 请求超时
**原因:** LLM调用时间过长  
**解决:** 增加超时时间或检查LLM配置

### 问题5: Response格式不对
**原因:** Python返回的数据格式与前端期望不一致  
**检查:** Python应该返回：
```json
{
  "success": true,
  "message": "...",
  "tools_used": [],
  "iterations": 1,
  "session_id": "...",
  "timestamp": "..."
}
```

## 🎯 快速调试命令

### 1. 重启Python服务
```bash
# 停止所有Python进程
taskkill /F /IM python.exe

# 重新启动
cd ai-service
python -m app.main
```

### 2. 重启Java服务
```bash
cd dcloud-aipan-master
mvn spring-boot:run
```

### 3. 清空前端缓存
```
浏览器 → F12 → Network → 勾选 "Disable cache"
硬刷新: Ctrl + Shift + R
```

### 4. 查看实时日志
**Java:**
- IDE控制台输出

**Python:**
```bash
cd ai-service
python -m app.main
# 或查看日志文件
tail -f logs/ai-service.log
```

## 📞 下一步

1. **重新测试:**
   - 刷新前端页面 (Ctrl + F5)
   - 进入AI助手
   - 发送消息
   - 观察浏览器Console日志

2. **查看日志:**
   - 浏览器Console: 应该看到 `🚀 [前端] 发送Agent请求`
   - Java控制台: 应该看到 `💬 Agent对话`
   - Python控制台: 应该看到 `📨 [API] 接收到Agent对话请求`

3. **如果还是不行:**
   - 截图浏览器Network标签的请求详情
   - 复制Java控制台的错误日志
   - 复制Python控制台的错误日志

## 🎉 成功标志

当一切正常时，你应该看到：

**浏览器Console:**
```
🚀 [前端] 发送Agent请求: {message: "...", session_id: "...", account_id: 1}
✅ [前端] 收到Agent响应: {success: true, message: "...", ...}
```

**Java日志:**
```
💬 Agent对话: 用户=1, 会话=..., 消息=...
📨 发送Agent对话请求: ...
💬 Agent对话成功: ...
```

**Python日志:**
```
📨 [API] 接收到Agent对话请求
✅ [API] Agent对话完成
```

---

**更新时间:** 2025-12-10  
**版本:** v1.0

