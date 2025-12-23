# 硅基流动API参数兼容性修复

## 问题诊断

### 错误信息
```
Error code: 400 - {'code': 20015, 'message': 'The parameter is invalid. Please check again.', 'data': None}
```

### 根本原因
硅基流动API不支持以下OpenAI参数：
1. ~~`top_p`~~ ✅ 已移除
2. ~~`response_format={"type": "json_object"}`~~ ✅ 已移除

## 已修复的地方

### 1. 异步文本生成（line 150）
```python
# 修复前
response = await self.client.chat.completions.create(
    model=self.model,
    messages=messages,
    temperature=temperature,
    max_tokens=max_tokens,
    top_p=top_p  # ❌ 不支持
)

# 修复后
response = await self.client.chat.completions.create(
    model=self.model,
    messages=messages,
    temperature=temperature,
    max_tokens=max_tokens
    # top_p 已移除 ✅
)
```

### 2. 流式生成（line 244）
```python
# 修复后
stream = await self.client.chat.completions.create(
    model=self.model,
    messages=messages,
    temperature=temperature,
    max_tokens=max_tokens,
    # top_p=top_p,  # 已移除 ✅
    stream=True
)
```

### 3. 文件分类（line 428）
```python
# 修复前
response = sync_client.chat.completions.create(
    model=self.model,
    messages=[...],
    temperature=0.3,
    max_tokens=200,
    response_format={"type": "json_object"}  # ❌ 不支持
)

# 修复后
response = sync_client.chat.completions.create(
    model=self.model,
    messages=[...],
    temperature=0.3,
    max_tokens=200
    # response_format 已移除 ✅
)
```

## 调用流程

### 图片OCR功能调用链
```
上传图片
  ↓
POST /api/multimodal/process/image-ocr
  ↓
ImageOCRService.process_image_complete()
  ↓
1. extract_text_ocr()           # PaddleOCR本地识别 ✅
  ↓
2. generate_vision_description() # 基础描述（不调用API）✅
  ↓
3. _generate_tags()              # 调用LLM生成标签 ⚠️
  ↓
  llm_service.generate()
    ↓
    _generate_openai()           # 这里报错！
```

### 标签生成的API调用
**文件**: `image_ocr_service.py:327`
```python
response = await llm_service.generate(
    prompt,
    temperature=0.5,
    max_tokens=100
)
```

**API请求**（修复后）:
```json
{
  "model": "Qwen/Qwen2.5-7B-Instruct",
  "messages": [
    {
      "role": "user",
      "content": "基于以下内容，生成5-10个关键标签..."
    }
  ],
  "temperature": 0.5,
  "max_tokens": 100
}
```

## 验证步骤

### 1. 重启服务
```bash
cd ai-service
bash start.sh
```

### 2. 检查日志
启动成功应该看到：
```
✅ 初始化OpenAI: Qwen/Qwen2.5-7B-Instruct
🌐 LLM直连，不使用代理
✅ PaddleOCR初始化成功
INFO:     Application startup complete.
```

### 3. 测试图片上传
上传一张包含文字的图片，应该：
- ✅ OCR识别文字
- ✅ 生成基础描述
- ✅ 调用LLM生成标签（不再报400错误）
- ✅ 存储到Milvus

### 4. 检查响应日志
```
🖼️ 开始完整处理图片: xxx.jpg
📝 OCR识别文字长度: 123 字符
📝 使用基础描述模式（Vision API暂不可用）
👁️ Vision描述: 这是一张JPEG格式的图片...
🤖 [LLMService] 开始生成文本
  提供商: openai
  模型: Qwen/Qwen2.5-7B-Instruct
✅ [LLMService] 文本生成完成
✅ 成功插入 1 条向量数据
✅ 图片处理完成
```

## 硅基流动API限制

### 支持的参数
- ✅ `model` - 必需
- ✅ `messages` - 必需
- ✅ `temperature` - 0-2之间
- ✅ `max_tokens` - 最大输出长度
- ✅ `stream` - 流式输出

### 不支持的参数
- ❌ `top_p` - 核采样
- ❌ `response_format` - JSON模式
- ❌ `frequency_penalty` - 频率惩罚
- ❌ `presence_penalty` - 存在惩罚
- ❌ `logit_bias` - 词元偏置

## 相关文档

- 硅基流动API文档: https://docs.siliconflow.cn/docs
- 支持的模型列表: https://docs.siliconflow.cn/docs/model-names
- 控制台: https://cloud.siliconflow.cn/console

## 下一步

如果仍然报400错误，请：

1. **检查API密钥**：
   ```bash
   cat ai-service/.env | grep OPENAI_API_KEY
   ```

2. **查看完整错误**：
   ```bash
   tail -f ai-service/logs/app.log
   ```

3. **手动测试API**：
   ```bash
   curl -X POST https://api.siliconflow.cn/v1/chat/completions \
     -H "Authorization: Bearer $OPENAI_API_KEY" \
     -H "Content-Type: application/json" \
     -d '{
       "model": "Qwen/Qwen2.5-7B-Instruct",
       "messages": [{"role": "user", "content": "你好"}],
       "temperature": 0.5,
       "max_tokens": 100
     }'
   ```

4. **切换模型**（如果当前模型有问题）：
   ```bash
   # 在.env中修改
   LLM_MODEL=Qwen/Qwen2.5-14B-Instruct