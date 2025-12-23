# 图片OCR功能快速测试指南

## ✅ 好消息：可以直接测试！

你**不需要修改前端**，只需要上传图片，系统会自动处理！

---

## 🚀 测试步骤

### 1. 安装Python依赖（推荐使用虚拟环境）

```bash
cd ai-service

# 方式1: 如果有虚拟环境，先激活
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 方式2: 如果没有虚拟环境，创建一个（推荐）
python -m venv venv
# Windows激活:
venv\Scripts\activate
# Linux/Mac激活:
source venv/bin/activate

# 安装依赖
pip install paddleocr paddlepaddle opencv-python loguru

# 或者使用requirements文件
pip install -r requirements_multimodal.txt
```

### 2. 启动服务

```bash
# Terminal 1: 启动Python AI服务（确保虚拟环境已激活）
cd ai-service
# 虚拟环境应该已激活，提示符前面会有(venv)
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

# Terminal 2: 启动Spring Boot服务
cd dcloud-aipan-master
mvn spring-boot:run
```

### 3. 上传图片测试

**方式1: 使用现有前端上传**
1. 打开浏览器访问前端页面
2. 登录账号
3. 上传任意图片（jpg, png, jpeg, gif, bmp, webp）
4. 系统会自动触发OCR+Vision处理

**方式2: 直接调用API测试**
```bash
# 使用curl测试（需要先获取token）
curl -X POST http://localhost:9090/api/ai/v1/multimodal/process/image-ocr \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "file_id": "123",
    "file_name": "test.jpg"
  }'
```

### 4. 查看处理结果

**查看后台日志**:
```
🚀 开始异步AI处理: accountFileId=123, fileName=test.jpg, fileType=.jpg
🖼️ 检测到图片文件，使用OCR+Vision处理: test.jpg
📝 OCR识别完成，共识别 15 行文字
✅ Vision描述生成成功
✅ 图片OCR+Vision处理成功: accountFileId=123, fileName=test.jpg
📝 OCR文字: 这是识别的文字内容...
👁️ Vision描述: 这张图片展示了...
```

### 5. 搜索测试

上传图片后，可以通过以下方式搜索：

**搜索OCR识别的文字**:
```bash
curl -X POST http://localhost:9090/api/ai/v1/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "图片中的文字",
    "top_k": 10
  }'
```

**搜索图片内容描述**:
```bash
curl -X POST http://localhost:9090/api/ai/v1/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "办公楼建筑",
    "top_k": 10
  }'
```

---

## 🔍 自动处理机制

### 当前配置（application-dev.yml）
```yaml
ai:
  auto-process:
    enabled: true  # 自动处理已启用
    file-types:
      - pdf
      - docx
      - xlsx
      - txt
      - md
      - jpg  # ✅ 图片自动处理
      - png  # ✅ 图片自动处理
```

### 处理流程

```
用户上传图片
    ↓
保存到MinIO
    ↓
检测到图片格式 → 自动触发
    ↓
AccountFileServiceImpl.autoProcessFileAsync()
    ↓
判断isImageFile() → true
    ↓
调用 aiService.processImageOCR()
    ↓
┌─────────────┬──────────────┬────────────┐
│ PaddleOCR   │ Groq Vision  │ LLM Tags   │
│ 文字识别    │ 图片理解     │ 标签生成   │
└─────────────┴──────────────┴────────────┘
    ↓
BGE向量化 → Milvus存储
    ↓
可搜索！
```

---

## 📋 测试检查清单

- [ ] Python AI服务启动成功（端口8000）
- [ ] Spring Boot服务启动成功（端口9090）
- [ ] Milvus服务运行正常
- [ ] 上传图片成功
- [ ] 后台日志显示"🖼️ 检测到图片文件"
- [ ] 后台日志显示"✅ 图片OCR+Vision处理成功"
- [ ] 可以通过OCR文字搜索到图片
- [ ] 可以通过描述内容搜索到图片

---

## ⚠️ 常见问题

### Q1: 上传图片后没有自动处理？
**检查**:
1. `application-dev.yml` 中 `ai.auto-process.enabled` 是否为 `true`
2. 图片格式是否在支持列表中（jpg, png, jpeg, gif, bmp, webp）
3. 查看后台日志是否有错误

### Q2: OCR识别失败？
**检查**:
1. PaddleOCR是否正确安装：`pip list | grep paddleocr`
2. 模型是否下载完成（首次运行会自动下载约100MB）
3. 图片是否包含文字

### Q3: Vision描述失败？
**检查**:
1. Groq API密钥是否配置正确（`ai-service/app/config.py`）
2. 网络是否能访问 `api.groq.com`
3. API配额是否用完

### Q4: 搜索不到图片？
**检查**:
1. Milvus服务是否运行
2. 查看日志是否显示"✅ 向量已存储到Milvus"
3. 等待几秒让向量索引生效

---

## 🎯 测试用例建议

### 测试1: 包含文字的图片
上传一张**名片、海报、截图**等包含文字的图片
- ✅ 应该识别出文字
- ✅ 应该生成准确描述
- ✅ 可以通过文字内容搜索

### 测试2: 纯图片（无文字）
上传一张**风景、人物、建筑**等照片
- ✅ OCR返回空（正常）
- ✅ Vision生成详细描述
- ✅ 可以通过描述搜索

### 测试3: 混合内容
上传一张**PPT截图、文档扫描件**
- ✅ OCR识别文字
- ✅ Vision理解整体布局
- ✅ 标签包含文档类型

---

## 📊 性能预期

| 图片大小 | OCR耗时 | Vision耗时 | 总耗时 |
|---------|--------|-----------|--------|
| <1MB    | 1-2秒  | 2-3秒     | 4-6秒  |
| 1-5MB   | 2-3秒  | 2-3秒     | 5-7秒  |
| >5MB    | 3-5秒  | 2-3秒     | 6-9秒  |

*注：使用GPU可提速3-5倍*

---

## ✨ 成功标志

当你看到以下日志时，说明一切正常：

```log
2025-12-11 13:30:15 🚀 开始异步AI处理: accountFileId=456, fileName=photo.jpg, fileType=.jpg
2025-12-11 13:30:15 🖼️ 检测到图片文件，使用OCR+Vision处理: photo.jpg
2025-12-11 13:30:17 📝 OCR识别完成，共识别 8 行文字
2025-12-11 13:30:19 ✅ Vision描述生成成功
2025-12-11 13:30:20 ✅ 向量已存储到Milvus: file_id=456
2025-12-11 13:30:20 ✅ 图片OCR+Vision处理成功: accountFileId=456, fileName=photo.jpg
```

---

## 🎉 现在就可以测试了！

1. 确保服务都启动
2. 上传任意图片
3. 等待5-10秒处理
4. 尝试搜索图片内容
5. 享受智能搜索的便利！

**不需要任何前端改动，直接上传图片即可自动处理！** 🚀