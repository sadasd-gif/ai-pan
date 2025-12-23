# 国内免费LLM API配置指南

## 推荐方案（按推荐程度排序）

### 🥇 方案1：DeepSeek（最推荐）
- **优势**：性能强大，价格最便宜，首月500万tokens免费
- **注册地址**：https://platform.deepseek.com
- **配置步骤**：

1. 访问 https://platform.deepseek.com 注册账号
2. 进入"API密钥"页面创建新密钥
3. 修改 `.env` 文件：

```bash
OPENAI_API_KEY=sk-你的DeepSeek密钥
OPENAI_BASE_URL=https://api.deepseek.com
LLM_MODEL=deepseek-chat
LLM_PROVIDER=openai
# LLM_PROXY=  # 注释掉，国内直连无需代理
```

### 🥈 方案2：硅基流动 SiliconFlow
- **优势**：免费额度多(200万tokens)，模型选择多
- **注册地址**：https://cloud.siliconflow.cn
- **配置步骤**：

1. 访问 https://cloud.siliconflow.cn 注册账号
2. 进入"API密钥"页面创建新密钥
3. 修改 `.env` 文件：

```bash
OPENAI_API_KEY=sk-你的硅基流动密钥
OPENAI_BASE_URL=https://api.siliconflow.cn/v1
LLM_MODEL=Qwen/Qwen2.5-7B-Instruct
LLM_PROVIDER=openai
# LLM_PROXY=  # 注释掉，国内直连无需代理
```

**可选模型**：
- `Qwen/Qwen2.5-7B-Instruct` - 通义千问（推荐）
- `deepseek-ai/DeepSeek-V2.5` - DeepSeek大模型
- `meta-llama/Llama-3.1-8B-Instruct` - Llama模型

### 🥉 方案3：阿里云百炼（通义千问）
- **优势**：阿里官方，稳定可靠
- **注册地址**：https://bailian.console.aliyun.com
- **配置步骤**：

1. 访问 https://bailian.console.aliyun.com 注册
2. 开通"模型服务灵积"，获取API Key
3. 修改 `.env` 文件：

```bash
OPENAI_API_KEY=sk-你的百炼密钥
OPENAI_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
LLM_MODEL=qwen-plus
LLM_PROVIDER=openai
# LLM_PROXY=  # 注释掉，国内直连无需代理
```

## Vision模型配置（图片理解）

目前图片OCR使用的是Groq的Vision模型，如果无法访问，可以：

### 选项1：禁用Vision功能
系统会自动降级使用基础描述，OCR功能仍然正常

### 选项2：使用国内Vision API
可以使用阿里云通义千问VL：

```python
# 修改 image_ocr_service.py 第238行
model="qwen-vl-plus"  # 通义千问视觉模型
```

配置：
```bash
OPENAI_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
OPENAI_API_KEY=你的阿里云API密钥
```

## 快速测试

配置完成后，重启服务：
```bash
cd ai-service
bash start.sh
```

查看日志，应该看到：
```
✅ 初始化OpenAI: deepseek-chat
🌐 LLM直连，不使用代理
```

## 费用对比

| 提供商 | 免费额度 | 价格（每百万tokens） | 推荐度 |
|--------|---------|---------------------|--------|
| DeepSeek | 首月500万 | ¥1（输入）/ ¥2（输出） | ⭐⭐⭐⭐⭐ |
| 硅基流动 | 200万 | 按模型不同 | ⭐⭐⭐⭐ |
| 阿里云百炼 | 100万 | ¥0.8-8（按模型） | ⭐⭐⭐⭐ |

## 常见问题

### Q: 提示"Connection error"
A: 检查 `.env` 中 `LLM_PROXY` 是否已注释掉

### Q: 提示"Invalid API key"  
A: 确认API密钥正确复制，没有多余空格

### Q: 如何查看API使用量？
A: 登录各平台控制台查看用量统计

## 推荐配置

**最佳性价比**：DeepSeek
- 便宜
- 性能好
- 国内访问快

**最多免费额度**：硅基流动
- 200万tokens
- 模型选择多
- 适合测试

**最稳定**：阿里云百炼
- 官方支持
- SLA保障
- 企业级服务