# PDF分类API 400错误修复

## 问题描述

上传PDF文件时，AI服务报错：
```
[2025-12-12 11:08:27,286] [   ERROR] llm_service.py:384 - ❌ 文件分类失败: Error code: 400 - {'code': 20015, 'message': 'The parameter is invalid. Please check again.', 'data': None}
[2025-12-12 11:08:27,453] [   ERROR] llm_service.py:291 - ❌ 标签生成失败: Error code: 400 - {'code': 20015, 'message': 'The parameter is invalid. Please check again.', 'data': None}
```

## 根本原因

硅基流动API对参数要求严格，之前的代码存在以下问题：

1. **缺少超时设置** - 可能导致请求挂起
2. **错误处理不完善** - 没有捕获API调用异常
3. **JSON解析不健壮** - 没有处理可能的markdown包裹

## 修复内容

### 1. `_generate_tags_openai` 方法（第311-351行）

**修复前的问题：**
- 没有超时设置
- 没有错误处理
- 直接split可能导致解析失败

**修复后：**
```python
def _generate_tags_openai(self, prompt: str) -> List[str]:
    """OpenAI生成标签（同步版本，用于非异步上下文）"""
    from openai import OpenAI
    
    try:
        # 添加超时设置
        if settings.LLM_PROXY:
            http_client = httpx.Client(proxy=settings.LLM_PROXY, timeout=30.0)
            sync_client = OpenAI(
                api_key=settings.OPENAI_API_KEY,
                base_url=settings.OPENAI_BASE_URL,
                http_client=http_client
            )
        else:
            sync_client = OpenAI(
                api_key=settings.OPENAI_API_KEY,
                base_url=settings.OPENAI_BASE_URL,
                timeout=30.0
            )
        
        # 只使用硅基流动API支持的基本参数
        response = sync_client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "你是一个专业的文件分类助手。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=100
            # 不使用其他参数，避免API不兼容
        )
        
        tags_text = response.choices[0].message.content.strip()
        tags = [tag.strip() for tag in tags_text.split(',')]
        return tags[:5]
    except Exception as e:
        logger.error(f"❌ OpenAI标签生成失败: {e}")
        raise
```

### 2. `_classify_openai` 方法（第410-454行）

**修复前的问题：**
- 没有超时设置
- 没有处理markdown包裹的JSON
- 错误处理不完善

**修复后：**
```python
def _classify_openai(self, prompt: str) -> Dict[str, Any]:
    """OpenAI分类（同步版本）"""
    from openai import OpenAI
    
    try:
        # 添加超时设置
        if settings.LLM_PROXY:
            http_client = httpx.Client(proxy=settings.LLM_PROXY, timeout=30.0)
            sync_client = OpenAI(
                api_key=settings.OPENAI_API_KEY,
                base_url=settings.OPENAI_BASE_URL,
                http_client=http_client
            )
        else:
            sync_client = OpenAI(
                api_key=settings.OPENAI_API_KEY,
                base_url=settings.OPENAI_BASE_URL,
                timeout=30.0
            )
        
        # 只使用硅基流动API支持的基本参数
        response = sync_client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "你是一个专业的文件分类助手，只返回JSON格式结果。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=200
            # 不使用 response_format、top_p 等不支持的参数
        )
        
        content = response.choices[0].message.content
        # 提取JSON（如果有markdown包裹）
        json_start = content.find('{')
        json_end = content.rfind('}') + 1
        if json_start >= 0 and json_end > json_start:
            json_str = content[json_start:json_end]
            return json.loads(json_str)
        else:
            return json.loads(content)
    except Exception as e:
        logger.error(f"❌ OpenAI分类失败: {e}")
        raise
```

### 3. `generate_summary` 方法中的OpenAI部分（第462-487行）

**修复内容：**
- 添加超时设置 `timeout=30.0`
- 添加注释说明不使用不兼容参数

## 修复要点

### ✅ 添加的功能
1. **超时设置** - 所有同步客户端添加 `timeout=30.0`
2. **Try-Catch** - 所有API调用添加异常处理
3. **智能JSON解析** - 处理markdown包裹的JSON响应
4. **详细日志** - 记录具体错误信息

### ❌ 移除的参数
确认所有方法都不使用以下硅基流动API不支持的参数：
- `top_p` - 核采样（已在之前修复中移除）
- `response_format` - JSON模式（已在之前修复中移除）
- `frequency_penalty` - 频率惩罚
- `presence_penalty` - 存在惩罚

## 测试步骤

### 1. 重启AI服务
```bash
cd ai-service
bash start.sh
```

### 2. 上传PDF文件测试
使用任意PDF文件上传，观察日志输出。

### 3. 预期结果
应该看到类似以下成功日志：
```
🤖 [LLMService] 开始生成文本
  提供商: openai
  模型: Qwen/Qwen2.5-7B-Instruct
  温度: 0.7
  最大tokens: 100
✅ [LLMService] 文本生成完成，响应长度: 50字符
```

### 4. 成功标志
- ✅ 没有 400 错误
- ✅ 成功生成标签
- ✅ 成功分类文件
- ✅ 返回分类结果给前端

## 如果仍有问题

### 检查API密钥
```bash
cat ai-service/.env | grep OPENAI_API_KEY
```

### 查看完整日志
```bash
tail -f ai-service/logs/app.log
```

### 手动测试API
```bash
curl -X POST https://api.siliconflow.cn/v1/chat/completions \
  -H "Authorization: Bearer sk-sopyfimasehitbbqnvcakjyltayoynnotekmrvuevkvtbgsm" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "Qwen/Qwen2.5-7B-Instruct",
    "messages": [{"role": "user", "content": "你好"}],
    "temperature": 0.7,
    "max_tokens": 100
  }'
```

### 切换模型（如果需要）
在 `.env` 文件中修改：
```bash
LLM_MODEL=Qwen/Qwen2.5-14B-Instruct
# 或
LLM_MODEL=Qwen/Qwen2.5-72B-Instruct
```

## 相关文档
- 硅基流动API文档: https://docs.siliconflow.cn/docs
- 之前的修复: `SILICONFLOW_API_FIX.md`