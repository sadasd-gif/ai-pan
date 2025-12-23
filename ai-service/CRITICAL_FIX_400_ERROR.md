# 🔴 关键修复：硅基流动API 400错误

## 问题根源 ⚠️

**发现了致命配置错误！**

### 配置不匹配问题

`.env` 文件中使用：
```bash
LLM_MODEL=Qwen/Qwen2.5-7B-Instruct
```

但 `config.py` 中读取的是：
```python
OPENAI_MODEL: str = ""  # 这个变量为空！
```

而 `llm_service.py` 使用的是：
```python
self.model = settings.OPENAI_MODEL  # 读到空字符串！
```

**结果**：API调用时model参数为空字符串`""`，导致400错误！

## 已修复内容 ✅

### 1. 修复 config.py

**文件**: `ai-service/app/config.py`

```python
# 修复前
OPENAI_MODEL: str = ""  # 空字符串

# 修复后  
LLM_MODEL: str = "Qwen/Qwen2.5-7B-Instruct"  # 默认值
OPENAI_MODEL: str = ""  # 向后兼容
```

### 2. 修复 llm_service.py

**文件**: `ai-service/app/services/llm_service.py`

```python
# 修复前
self.model = settings.OPENAI_MODEL  # 读到空字符串

# 修复后
self.model = settings.LLM_MODEL or settings.OPENAI_MODEL  # 优先LLM_MODEL
if not self.model:
    raise ValueError("LLM_MODEL配置未设置")
```

### 3. 增强日志输出

添加了详细的初始化日志：
```python
logger.info(f"✅ 初始化OpenAI兼容API: {self.model}")
logger.info(f"📍 API地址: {settings.OPENAI_BASE_URL}")
logger.info(f"🔑 API Key: {settings.OPENAI_API_KEY[:15]}...")
```

添加了详细的调用日志：
```python
logger.info(f"🔧 [标签生成] 模型: {self.model}")
logger.info(f"🔧 [标签生成] 参数 - temperature: {temperature_val}")
logger.info(f"🔧 [标签生成] 参数 - max_tokens: {max_tokens_val}")
```

## 验证步骤

### 1. 重启服务
```bash
cd ai-service
bash start.sh
```

### 2. 检查启动日志

应该看到：
```
✅ 初始化OpenAI兼容API: Qwen/Qwen2.5-7B-Instruct
📍 API地址: https://api.siliconflow.cn/v1
🔑 API Key: sk-sopyfimasehitbbqnvcakjy...
```

**如果看到模型为空或其他值，说明配置还有问题！**

### 3. 上传PDF测试

应该看到：
```
🔧 [文件分类] 模型: Qwen/Qwen2.5-7B-Instruct
🔧 [文件分类] API Base: https://api.siliconflow.cn/v1
🔧 [文件分类] 参数 - temperature: 0.3 (type: float)
🔧 [文件分类] 参数 - max_tokens: 200 (type: int)
✅ [文件分类] 成功: 工作文档/技术文档
```

### 4. 成功标志

- ✅ 没有400错误
- ✅ 能看到详细的调试日志
- ✅ 文件分类成功
- ✅ 标签生成成功
- ✅ 摘要生成成功

## 为什么会有这个问题？

1. **历史遗留**：项目从Groq迁移到硅基流动
2. **配置不统一**：`.env`用`LLM_MODEL`，代码读`OPENAI_MODEL`
3. **没有校验**：没有检查model是否为空
4. **日志不足**：无法快速定位问题

## 防止类似问题

### 在初始化时校验配置
```python
if not self.model:
    raise ValueError("LLM_MODEL配置未设置，请检查.env文件")
```

### 统一配置变量名
建议统一使用 `LLM_MODEL`，而不是混用 `OPENAI_MODEL`

### 增强日志
在关键位置添加配置日志，方便快速定位问题

## 相关文件

- ✅ `ai-service/app/config.py` - 配置管理
- ✅ `ai-service/app/services/llm_service.py` - LLM服务
- ✅ `ai-service/.env` - 环境变量
- 📘 `ai-service/PDF_CLASSIFICATION_FIX.md` - API参数修复
- 📘 `ai-service/PDF_OCR_FIX_GUIDE.md` - PDF处理增强

## 总结

这是一个**配置读取错误**导致的问题，而不是API参数问题！

- ❌ 错误诊断：以为是temperature、max_tokens等参数格式问题
- ✅ 实际问题：model参数为空字符串，硅基流动API无法识别

现在重启服务后应该完全正常了！