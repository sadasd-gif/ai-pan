# PyCharm配置指南

## 🎯 问题1：PyCharm中配置Python解释器

### 步骤1：打开解释器设置
1. 打开PyCharm
2. 点击右下角的Python解释器图标，或者：
   - `File` → `Settings` (Windows/Linux)
   - `PyCharm` → `Preferences` (Mac)
3. 选择 `Project: ai-service` → `Python Interpreter`

### 步骤2：添加WSL解释器
1. 点击齿轮图标 ⚙️ → `Add...`
2. 选择 `WSL`
3. 选择Linux发行版（应该显示Ubuntu）
4. Python解释器路径填写：
   ```
   /home/jhx/miniconda3/envs/ai-netdisk/bin/python
   ```
5. 点击 `OK`

### 步骤3：验证
- 解释器应该显示：`Python 3.10 (ai-netdisk) WSL`
- 包列表中应该能看到paddleocr、torch等

## 🚀 问题2：简化启动流程

### 方法1：使用启动脚本（推荐）⭐

已经创建了`start.sh`脚本，使用方法：

```bash
# 赋予执行权限（只需一次）
chmod +x start.sh

# 以后每次启动只需要：
./start.sh
```

### 方法2：在PyCharm中配置运行配置

1. 点击右上角 `Add Configuration...`
2. 点击 `+` → `Python`
3. 配置如下：
   - **Name**: AI Service
   - **Script path**: 选择 `app/main.py`
   - **Parameters**: 留空
   - **Python interpreter**: 选择前面配置的WSL解释器
   - **Working directory**: `/mnt/d/dcloud-aipan-master/ai-service`
   - **Environment variables**: 添加 `HF_ENDPOINT=https://hf-mirror.com`

4. 点击 `OK`

现在可以直接点击▶️运行按钮启动服务！

### 方法3：创建bash别名（终极简化）

编辑WSL的`.bashrc`：

```bash
nano ~/.bashrc

# 在文件末尾添加：
alias start-ai='cd /mnt/d/dcloud-aipan-master/ai-service && conda activate ai-netdisk && export HF_ENDPOINT=https://hf-mirror.com && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload'

# 保存后执行：
source ~/.bashrc
```

以后只需要在任何位置输入：
```bash
start-ai
```

## 📊 启动时日志分析

### 正常日志（可以忽略）

```
⚠️ UserWarning: pkg_resources is deprecated
⚠️ UserWarning: No ccache found
```
这些是警告，不影响功能。

### 首次启动会下载（只下载一次）

1. **PaddleOCR模型**（约18MB）：
   - 检测模型：4.89M
   - 识别模型：11.0M  
   - 方向分类：2.19M

2. **Embedding模型**（约1.3GB）：
   - BGE-Large-ZH模型
   - 首次下载需要1-2分钟
   - 下载后会缓存在 `~/.cache/huggingface/`

### 成功启动标志

看到这个就说明成功了：
```
✅ 已连接到Milvus
✅ Collection 'document_vectors' 已加载
✅ Embedding模型加载成功
📊 向量维度: 1024
INFO: Uvicorn running on http://0.0.0.0:8000
```

## ⚡ 快速启动对比

| 方法 | 命令 | 优点 |
|-----|------|------|
| **原始方式** | `conda activate ai-netdisk && export HF_ENDPOINT=... && python -m uvicorn...` | 麻烦 |
| **脚本方式** | `./start.sh` | 简单 ⭐ |
| **别名方式** | `start-ai` | 最简单 ⭐⭐ |
| **PyCharm** | 点击▶️按钮 | 图形化 ⭐⭐⭐ |

## 🎯 推荐配置

1. **开发时**：使用PyCharm运行配置（方便调试）
2. **测试时**：使用`./start.sh`脚本
3. **日常使用**：配置bash别名`start-ai`

## 🔧 故障排除

### 如果PyCharm找不到WSL解释器

1. 确保已安装WSL插件
2. 确认conda环境存在：
   ```bash
   conda env list
   ```
3. 手动指定完整路径

### 如果启动后无法访问

- 检查Milvus是否运行：`docker ps`
- 检查MySQL是否运行
- 检查端口8000是否被占用：`lsof -i:8000`

## ✅ 完成配置后

你可以通过以下任一方式启动服务：
1. PyCharm中点击▶️运行
2. 终端中执行`./start.sh`
3. 终端中执行`start-ai`（如果配置了别名）

启动后访问：
- API文档: http://localhost:8000/docs
- 健康检查: http://localhost:8000/health