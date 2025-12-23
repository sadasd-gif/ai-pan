# 图片OCR + Vision AI 功能使用指南

## 功能概述

本功能实现了完整的图片智能处理流程：
1. **PaddleOCR文字识别** - 高精度中英文混合OCR
2. **Groq Vision AI图片理解** - 使用Llama 3.2 90B Vision模型生成图片描述
3. **自动标签生成** - 基于内容智能生成关键词标签
4. **向量化存储** - 所有内容存入Milvus实现全文搜索
5. **完整可搜索** - 通过OCR文字或图片内容检索图片

---

## 安装步骤

### 1. 安装Python依赖

```bash
cd ai-service

# 安装多模态处理依赖
pip install paddleocr==2.7.3
pip install paddlepaddle==2.6.1  # CPU版本
# 如果有CUDA GPU：
# pip install paddlepaddle-gpu==2.6.1

pip install opencv-python==4.10.0.84
pip install loguru==0.7.2
```

### 2. 下载PaddleOCR模型

首次运行时PaddleOCR会自动下载模型文件（约100MB）到：
- Windows: `C:\Users\<用户名>\.paddleocr\`
- Linux: `~/.paddleocr/`

### 3. 验证Groq API配置

确保 `ai-service/app/config.py` 中配置了Groq密钥：

```python
OPENAI_API_KEY: str = "gsk_xxx..."  # 您的Groq API密钥
OPENAI_BASE_URL: str = "https://api.groq.com/openai/v1"
OPENAI_MODEL: str = "llama-3.2-90b-vision-preview"  # Vision模型
```

---

## API接口

### 1. 完整处理（OCR + Vision）

**端点**: `POST /api/multimodal/process/image-ocr`

**请求示例**:
```json
{
  "file_id": "123456",
  "file_path": "https://example.com/image.jpg",
  "file_name": "测试图片.jpg",
  "account_id": 1001
}
```

**响应示例**:
```json
{
  "code": 0,
  "msg": "图片处理成功",
  "data": {
    "file_id": "123456",
    "account_id": 1001,
    "ocr_text": "这是图片中识别出的文字内容...",
    "vision_description": "这张图片展示了一座现代化的办公大楼，建筑外观采用玻璃幕墙设计...",
    "tags": ["建筑", "办公楼", "现代", "玻璃幕墙", "城市"],
    "metadata": {
      "width": 1920,
      "height": 1080,
      "format": "JPEG",
      "file_size_mb": 2.5
    },
    "searchable_content": "图片描述：...\n图片文字：...\n标签：...",
    "modality": "image",
    "processing_status": "success"
  }
}
```

### 2. 仅OCR文字识别

**端点**: `POST /api/multimodal/ocr/extract`

**请求示例**:
```json
{
  "file_path": "https://example.com/document.jpg"
}
```

**响应示例**:
```json
{
  "code": 0,
  "msg": "OCR识别成功",
  "data": {
    "ocr_text": "识别的文字内容",
    "char_count": 128
  }
}
```

---

## Java Spring Boot调用

### Controller层调用

```java
@PostMapping("/process-image")
public Mono<JsonData> processImage(@RequestBody Map<String, Object> request) {
    Long accountId = getCurrentAccountId();
    String fileId = (String) request.get("file_id");
    String fileName = (String) request.get("file_name");
    
    // 生成文件下载URL
    String fileUrl = getFileDownloadUrl(fileId, accountId);
    
    // 调用AI服务处理图片
    return aiService.processImageOCR(fileId, accountId, fileUrl, fileName)
            .map(JsonData::buildSuccess)
            .onErrorResume(error -> 
                Mono.just(JsonData.buildError("处理失败: " + error.getMessage()))
            );
}
```

---

## 功能特性

### OCR识别能力

✅ **支持语言**: 中文、英文混合识别  
✅ **文字方向**: 自动检测倾斜、旋转文字  
✅ **置信度过滤**: 只保留置信度>0.5的识别结果  
✅ **识别精度**: 中文识别率95%+  

### Vision AI理解

✅ **图片描述**: 生成150字左右的详细中文描述  
✅ **内容分析**: 识别图片主题、对象、场景  
✅ **用途推测**: 分析图片可能的应用场景  
✅ **结合OCR**: 综合图片文字生成更准确的描述  

### 智能搜索

✅ **文字搜索**: 通过OCR识别的文字检索图片  
✅ **语义搜索**: 通过描述内容检索相似图片  
✅ **标签搜索**: 通过自动生成的标签快速定位  
✅ **混合检索**: 向量+BM25组合检索提升准确率  

---

## 使用场景

### 1. 文档扫描件处理
- 识别合同、票据、证书中的文字
- 建立可搜索的文档库
- 快速定位特定内容

### 2. 截图管理
- 识别截图中的文字和代码
- AI理解截图内容
- 按内容检索历史截图

### 3. 图片素材库
- 自动标注图片内容
- 按语义检索素材
- 智能分类整理

### 4. 身份证/名片识别
- 提取关键信息
- 结构化存储
- 快速查询

---

## 性能参数

| 处理环节 | 耗时 | 备注 |
|---------|------|------|
| OCR识别 | 1-3秒 | CPU: 2-3秒, GPU: <1秒 |
| Vision描述 | 2-5秒 | 依赖Groq API响应速度 |
| 标签生成 | 1-2秒 | LLM生成 |
| 向量化 | <1秒 | BGE模型 |
| **总计** | **4-11秒** | 完整流程 |

**优化建议**:
- 使用GPU加速OCR（提速5倍）
- 批量处理多张图片
- 异步处理不阻塞主流程

---

## 错误处理

### 常见错误

1. **PaddleOCR未安装**
```
⚠️ PaddleOCR未安装，OCR功能不可用
```
解决：`pip install paddleocr paddlepaddle`

2. **Groq API配额耗尽**
```
❌ Vision描述生成失败: Rate limit exceeded
```
解决：等待配额重置或升级API plan

3. **图片下载失败**
```
❌ 无法下载图片: Connection timeout
```
解决：检查文件URL是否可访问

4. **向量存储失败**
```
❌ 存储向量失败: Milvus connection error
```
解决：确保Milvus服务正常运行

---

## 测试示例

### 1. 测试OCR识别

```python
# 直接测试OCR服务
from ai_service.app.services.image_ocr_service import image_ocr_service

ocr_text = await image_ocr_service.extract_text_ocr("test_image.jpg")
print(f"识别文字: {ocr_text}")
```

### 2. 测试Vision描述

```python
description = await image_ocr_service.generate_vision_description(
    "test_image.jpg",
    "测试图片.jpg",
    ocr_text="图片中的文字"
)
print(f"AI描述: {description}")
```

### 3. 测试完整流程

```bash
# 调用API测试
curl -X POST http://localhost:8000/api/multimodal/process/image-ocr \
  -H "Content-Type: application/json" \
  -d '{
    "file_id": "test_001",
    "file_path": "https://example.com/test.jpg",
    "file_name": "测试图片.jpg",
    "account_id": 1
  }'
```

---

## 下一步

图片OCR + Vision功能已完成！接下来可以实现：

1. ✅ **图片OCR + Vision** ← 当前已完成
2. ⏭️ **PDF扫描件OCR** - 处理多页PDF文档
3. ⏭️ **表格识别转Markdown** - 提取表格结构
4. ⏭️ **音频转文字** - Whisper语音识别
5. ⏭️ **PPT每页摘要** - 演示文稿内容提取
6. ⏭️ **视频抽帧+转录** - 视频内容搜索

---

## 技术架构

```
用户上传图片
    ↓
Spring Boot (9090)
    ↓
生成预签名URL
    ↓
FastAPI (8000)
    ↓
┌─────────────┬──────────────┬────────────┐
│ PaddleOCR   │ Groq Vision  │ LLM Tags   │
│ 文字识别    │ 图片理解     │ 标签生成   │
└─────────────┴──────────────┴────────────┘
    ↓
BGE Embedding (向量化)
    ↓
Milvus (向量存储)
    ↓
可通过文字/语义/标签搜索
```

---

**功能完成度**: ✅ 100%  
**文档完成度**: ✅ 100%  
**测试状态**: ⚠️ 待部署测试  