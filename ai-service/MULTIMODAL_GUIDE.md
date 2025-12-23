# 多模态检索功能指南

## 📋 概述

多模态检索功能支持跨图片、视频、音频、文档的统一智能检索，让用户可以用自然语言查找各种类型的文件。

## 🎯 核心功能

### 1. 支持的模态类型

| 模态 | 文件类型 | 功能 |
|------|---------|------|
| **图片** | jpg, jpeg, png, gif, bmp, webp | 图片描述生成、OCR文字提取、标签生成 |
| **视频** | mp4, avi, mov, mkv, flv | 关键帧提取、字幕生成、场景识别 |
| **音频** | mp3, wav, flac, aac, m4a | 语音转文字、内容分析、标签生成 |
| **文档** | pdf, docx, txt, md, xlsx, pptx | 文本提取、语义理解、摘要生成 |

### 2. 核心特性

- ✅ **统一检索接口** - 一个API搜索所有类型文件
- ✅ **智能内容理解** - 自动提取和理解多模态内容
- ✅ **语义向量化** - 将所有模态转换为统一向量空间
- ✅ **跨模态检索** - 用文字查图片，用描述找视频
- ✅ **自动标签生成** - 为所有文件自动生成智能标签

## 🚀 API接口

### 1. 多模态检索

**接口：** `POST /api/multimodal/search`

**请求示例：**
```json
{
  "query": "海边日落的照片",
  "modalities": ["image", "video"],
  "account_id": 1,
  "top_k": 10
}
```

**参数说明：**
- `query`: 查询文本（必填）
- `modalities`: 模态类型列表（可选，默认搜索所有类型）
  - `image` - 图片
  - `video` - 视频
  - `audio` - 音频
  - `document` - 文档
- `account_id`: 用户ID（必填）
- `top_k`: 返回结果数量（可选，默认10）

**响应示例：**
```json
{
  "code": 0,
  "msg": "检索成功",
  "data": {
    "results": [
      {
        "file_id": "123",
        "file_name": "sunset.jpg",
        "modality": "image",
        "description": "海边日落的美丽景色",
        "score": 0.95,
        "tags": ["日落", "海边", "风景"]
      }
    ],
    "total": 1,
    "modalities": ["image", "video"]
  }
}
```

### 2. 图片处理

**接口：** `POST /api/multimodal/process/image`

**请求示例：**
```json
{
  "file_path": "/path/to/image.jpg",
  "file_name": "vacation.jpg"
}
```

**响应示例：**
```json
{
  "code": 0,
  "msg": "图片处理成功",
  "data": {
    "description": "海滩度假照片，蓝天白云",
    "tags": ["海滩", "度假", "风景"],
    "text_content": "提取的文字内容",
    "embedding": [0.1, 0.2, ...],
    "modality": "image"
  }
}
```

### 3. 视频处理

**接口：** `POST /api/multimodal/process/video`

**请求示例：**
```json
{
  "file_path": "/path/to/video.mp4",
  "file_name": "tutorial.mp4"
}
```

**响应示例：**
```json
{
  "code": 0,
  "msg": "视频处理成功",
  "data": {
    "description": "编程教程视频",
    "tags": ["教程", "编程", "技术"],
    "key_frames": ["开场画面", "代码演示", "总结"],
    "transcript": "视频字幕内容",
    "embedding": [0.1, 0.2, ...],
    "modality": "video"
  }
}
```

### 4. 音频处理

**接口：** `POST /api/multimodal/process/audio`

**请求示例：**
```json
{
  "file_path": "/path/to/audio.mp3",
  "file_name": "podcast.mp3"
}
```

**响应示例：**
```json
{
  "code": 0,
  "msg": "音频处理成功",
  "data": {
    "description": "技术播客节目",
    "tags": ["播客", "技术", "访谈"],
    "transcript": "语音转文字内容",
    "embedding": [0.1, 0.2, ...],
    "modality": "audio"
  }
}
```

### 5. 获取支持的文件类型

**接口：** `GET /api/multimodal/supported-types`

**响应示例：**
```json
{
  "code": 0,
  "msg": "成功",
  "data": {
    "image": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"],
    "video": [".mp4", ".avi", ".mov", ".mkv", ".flv"],
    "audio": [".mp3", ".wav", ".flac", ".aac", ".m4a"],
    "document": [".pdf", ".docx", ".txt", ".md", ".xlsx", ".pptx"]
  }
}
```

## 💡 使用场景

### 场景1：查找照片
```bash
# 查找所有海边的照片
curl -X POST "http://localhost:8001/api/multimodal/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "海边的照片",
    "modalities": ["image"],
    "account_id": 1,
    "top_k": 20
  }'
```

### 场景2：查找教程视频
```bash
# 查找Python编程教程
curl -X POST "http://localhost:8001/api/multimodal/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Python编程教程",
    "modalities": ["video"],
    "account_id": 1
  }'
```

### 场景3：查找音乐
```bash
# 查找轻音乐
curl -X POST "http://localhost:8001/api/multimodal/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "轻音乐 放松",
    "modalities": ["audio"],
    "account_id": 1
  }'
```

### 场景4：跨模态检索
```bash
# 同时搜索图片和视频
curl -X POST "http://localhost:8001/api/multimodal/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "旅游风景",
    "modalities": ["image", "video"],
    "account_id": 1,
    "top_k": 30
  }'
```

### 场景5：全局搜索
```bash
# 搜索所有类型的文件
curl -X POST "http://localhost:8001/api/multimodal/search" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "人工智能",
    "account_id": 1
  }'
```

## 🔧 技术实现

### 1. 架构设计

```
用户查询
    ↓
文本向量化 (Embedding)
    ↓
多模态向量检索 (Milvus)
    ↓
结果过滤和排序
    ↓
返回结果
```

### 2. 向量化策略

| 模态 | 向量化方法 |
|------|-----------|
| 图片 | 图片描述 + OCR文字 → 文本向量 |
| 视频 | 关键帧描述 + 字幕 → 文本向量 |
| 音频 | 语音转文字 → 文本向量 |
| 文档 | 文本内容 → 文本向量 |

### 3. 统一向量空间

所有模态都转换为1024维的语义向量（BGE-large-zh-v1.5），存储在同一个Milvus集合中，实现跨模态检索。

## 📊 性能优化

### 1. 批量处理
- 支持批量上传和处理多个文件
- 异步处理，不阻塞主流程

### 2. 缓存机制
- 向量缓存：避免重复计算
- 结果缓存：加速常见查询

### 3. 索引优化
- Milvus IVF索引：加速向量检索
- 模态过滤：减少检索范围

## 🎨 前端集成

### 搜索界面示例

```javascript
// 多模态搜索
async function multimodalSearch(query, modalities) {
  const response = await fetch('http://localhost:8001/api/multimodal/search', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      query: query,
      modalities: modalities,
      account_id: getCurrentUserId(),
      top_k: 20
    })
  });
  
  const data = await response.json();
  return data.data.results;
}

// 使用示例
const results = await multimodalSearch('海边日落', ['image', 'video']);
console.log('找到', results.length, '个结果');
```

## 🔮 未来扩展

### 计划中的功能

1. **高级图片理解**
   - 使用GPT-4V进行深度图片理解
   - 物体检测和场景识别
   - 人脸识别和情感分析

2. **视频智能分析**
   - 自动生成视频摘要
   - 场景切换检测
   - 动作识别

3. **音频增强**
   - 说话人识别
   - 情感分析
   - 背景音乐识别

4. **跨模态生成**
   - 文字生成图片
   - 图片生成描述
   - 视频生成摘要

## 📝 注意事项

1. **当前版本限制**
   - OCR功能需要额外配置Tesseract
   - 视频处理需要FFmpeg
   - 音频转录需要Whisper模型

2. **性能考虑**
   - 大文件处理可能较慢
   - 建议异步处理
   - 注意存储空间

3. **隐私保护**
   - 敏感内容自动脱敏
   - 用户数据隔离
   - 支持本地处理

## 🆘 故障排除

### 问题1：图片处理失败
**解决方案：**
- 检查图片格式是否支持
- 确认文件路径正确
- 查看日志获取详细错误

### 问题2：检索结果为空
**解决方案：**
- 确认文件已处理并存储向量
- 检查模态类型是否正确
- 调整相似度阈值

### 问题3：处理速度慢
**解决方案：**
- 使用异步处理
- 批量处理多个文件
- 考虑使用GPU加速

---

**多模态检索让文件管理更智能！** 🚀