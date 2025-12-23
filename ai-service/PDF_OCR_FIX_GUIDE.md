# PDF文本提取0字符问题修复指南

## 问题描述

上传PDF文件时，提取到的文本长度为0字符，导致无法分类：
```
2025-12-12 11:14:45.053 | SUCCESS | document_processor:extract_text:74 - ✅ 文本提取完成: 0 字符
[2025-12-12 11:14:45,053] [ERROR] classification.py:119 - ❌ 分类失败: 400: 文件内容为空或过短，无法分类
```

## 根本原因

PDF文件有两种类型：
1. **文字PDF** - 包含可提取的文字层（用PyPDF2可以提取）
2. **扫描PDF/图片PDF** - 只有图片，没有文字层（需要OCR识别）

之前的代码只支持文字PDF，遇到扫描PDF就返回空字符串。

## 解决方案

### 1. 增强PDF处理能力

升级PDF处理逻辑，支持两种类型：

**文件**: `ai-service/app/services/document_processor.py`

新的处理流程：
```
1. 使用PyMuPDF尝试提取文字
   ├─ 成功 → 返回文字内容
   └─ 失败（扫描PDF）
       └─ 2. 将PDF转为图片
           └─ 3. 使用OCR识别文字
               ├─ 成功 → 返回OCR文字
               └─ 失败 → 返回空字符串
```

**优势**：
- ✅ PyMuPDF比PyPDF2更强大，提取准确率更高
- ✅ 自动识别扫描PDF并启用OCR
- ✅ 处理前5页（避免太慢）
- ✅ 降级机制：PyMuPDF失败时使用PyPDF2

### 2. 安装依赖

#### 步骤1: 安装PyMuPDF
```bash
cd ai-service
pip install PyMuPDF==1.24.14
```

或者重新安装所有依赖：
```bash
pip install -r requirements.txt
```

#### 步骤2: 确保OCR环境正常

**Windows系统**:
```bash
# 1. 检查Tesseract是否已安装
tesseract --version

# 2. 如果未安装，下载安装：
# https://github.com/UB-Mannheim/tesseract/wiki
# 选择：tesseract-ocr-w64-setup-5.3.3.20231005.exe

# 3. 安装后添加到PATH环境变量
# 通常安装路径：C:\Program Files\Tesseract-OCR

# 4. 下载中文语言包
# 下载 chi_sim.traineddata 放到：
# C:\Program Files\Tesseract-OCR\tessdata\
```

**Linux系统**:
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr tesseract-ocr-chi-sim
```

**验证OCR**:
```bash
tesseract --list-langs
# 应该看到 chi_sim 和 eng
```

### 3. 重启服务

```bash
cd ai-service
bash start.sh
```

## 测试步骤

### 1. 测试文字PDF
上传一个包含可复制文字的PDF，应该看到：
```
📖 PDF总页数: 3
✅ 文字PDF提取成功: 1234 字符
✅ 文本提取完成: 1234 字符
```

### 2. 测试扫描PDF
上传一个扫描版PDF，应该看到：
```
📖 PDF总页数: 3
⚠️ 未提取到文字，尝试OCR识别（扫描PDF）
🔍 开始OCR识别前5页...
  📄 第1页 OCR完成: 456 字符
  📄 第2页 OCR完成: 523 字符
✅ OCR识别完成: 1234 字符
✅ 文本提取完成: 1234 字符
```

### 3. 完整分类流程
上传PDF后应该：
- ✅ 成功提取文字（文字PDF或OCR识别）
- ✅ 调用LLM生成分类
- ✅ 调用LLM生成标签
- ✅ 返回分类结果

## 性能优化

### OCR处理限制
- 只处理前5页（避免处理太慢）
- 使用300 DPI（平衡质量和速度）
- 自动清理临时文件

### 建议
如果经常处理大量扫描PDF：
1. 考虑增加页数限制（修改 `max_pages`）
2. 使用GPU加速OCR（PaddleOCR）
3. 异步处理，避免阻塞主线程

## 故障排查

### 问题1: PyMuPDF导入失败
```python
ModuleNotFoundError: No module named 'fitz'
```

**解决**:
```bash
pip install PyMuPDF==1.24.14
```

### 问题2: OCR识别失败
```
⚠️ 第1页 OCR失败: Tesseract not found
```

**解决**:
1. 安装Tesseract-OCR
2. 添加到系统PATH
3. 下载中文语言包

### 问题3: 中文识别乱码
```
⚠️ OCR识别到乱码
```

**解决**:
```bash
# 确保安装了中文语言包
tesseract --list-langs | grep chi_sim

# 如果没有，下载chi_sim.traineddata到tessdata目录
```

### 问题4: 内存占用过高
**解决**:
- 减少OCR页数（修改 `max_pages = min(3, total_pages)`）
- 降低DPI（修改 `Matrix(200/72, 200/72)`）

## 相关文件

- PDF处理器: `ai-service/app/services/document_processor.py`
- 分类API: `ai-service/app/api/classification.py`
- LLM服务: `ai-service/app/services/llm_service.py`
- 依赖清单: `ai-service/requirements.txt`

## 补充说明

### PyMuPDF vs PyPDF2

| 特性 | PyMuPDF | PyPDF2 |
|------|---------|--------|
| 文字提取准确率 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| 处理速度 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| 图片转换 | ✅ 支持 | ❌ 不支持 |
| 复杂PDF | ✅ 支持 | ⚠️ 部分支持 |
| 依赖大小 | 较大 | 较小 |

推荐使用PyMuPDF作为主要工具，PyPDF2作为降级备用。

## 下一步优化

1. **异步OCR**: 避免阻塞请求
2. **缓存结果**: 相同文件不重复OCR
3. **进度反馈**: 实时显示OCR进度
4. **批量处理**: 支持批量OCR任务
5. **GPU加速**: 使用PaddleOCR替代Tesseract