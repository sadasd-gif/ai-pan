# 代理配置指南

## 问题背景

之前的代理配置存在以下问题：
1. 使用全局环境变量 `HTTP_PROXY` 和 `HTTPS_PROXY` 会影响所有网络请求
2. Embedding模型从国内镜像下载时不需要代理，但被全局代理影响
3. 图片下载、MinIO访问等本地服务也被代理影响，导致连接失败
4. 只有访问国外的LLM API（如Groq）才真正需要代理

## 解决方案

### 核心思路
**不设置全局代理环境变量，只在LLM服务中使用专用代理配置**

### 修改的文件

#### 1. [`.env`](ai-service/.env:26)
```bash
# 旧配置（影响所有网络请求）
HTTP_PROXY=http://127.0.0.1:33210
HTTPS_PROXY=http://127.0.0.1:33210

# 新配置（仅用于LLM API）
LLM_PROXY=http://127.0.0.1:33210
```

#### 2. [`config.py`](ai-service/app/config.py:47)
```python
# 旧配置
HTTP_PROXY: Optional[str] = None
HTTPS_PROXY: Optional[str] = None

# 新配置
LLM_PROXY: Optional[str] = None  # LLM专用代理
```

#### 3. [`llm_service.py`](ai-service/app/services/llm_service.py:28)
```python
# 旧代码
if settings.HTTP_PROXY or settings.HTTPS_PROXY:
    proxy_url = settings.HTTPS_PROXY or settings.HTTP_PROXY
    http_client = httpx.AsyncClient(proxy=proxy_url)

# 新代码
if settings.LLM_PROXY:
    http_client = httpx.AsyncClient(proxy=settings.LLM_PROXY)
```

#### 4. [`embedding_service.py`](ai-service/app/services/embedding_service.py:26)
```python
# 移除了临时清除代理的逻辑
# 因为现在没有全局代理，直接使用国内镜像即可
```

## 配置说明

### 使用场景

#### 场景1：国内环境，可直接访问Groq
```bash
# .env 文件
# LLM_PROXY=  # 注释掉或不设置
```

#### 场景2：需要代理访问Groq
```bash
# .env 文件
LLM_PROXY=http://127.0.0.1:33210  # 设置你的代理地址
```

### 各服务的网络访问

| 服务 | 目标 | 是否使用代理 | 说明 |
|-----|------|------------|------|
| Embedding模型 | hf-mirror.com | ❌ 否 | 使用国内镜像，无需代理 |
| LLM API (Groq) | api.groq.com | ✅ 是 | 使用 LLM_PROXY 配置 |
| 图片下载 | MinIO/本地 | ❌ 否 | 本地服务，无需代理 |
| Spring Boot | localhost:9090 | ❌ 否 | 本地服务，无需代理 |
| MySQL | localhost:3306 | ❌ 否 | 本地服务，无需代理 |
| Redis | localhost:6379 | ❌ 否 | 本地服务，无需代理 |
| Milvus | localhost:19530 | ❌ 否 | 本地服务，无需代理 |

## 优势

1. ✅ **精确控制**：只有LLM API使用代理
2. ✅ **避免干扰**：本地服务不受代理影响
3. ✅ **性能优化**：国内服务直连，速度更快
4. ✅ **灵活配置**：可随时开启/关闭代理

## 故障排除

### 问题1：LLM调用403错误
```
Error code: 403 - {'error': {'message': 'Forbidden'}}
```
**原因**：未设置代理或代理不可用  
**解决**：检查 `.env` 中的 `LLM_PROXY` 配置，确保代理服务运行正常

### 问题2：图片上传失败
```
httpx.ConnectError: All connection attempts failed
```
**原因**：全局代理影响了本地服务访问  
**解决**：确认已移除 `HTTP_PROXY` 和 `HTTPS_PROXY` 环境变量

### 问题3：Embedding模型下载失败
```
Failed to establish a new connection: [Errno 111] Connection refused
```
**原因**：代理影响了国内镜像访问  
**解决**：确认使用新的配置方案，不设置全局代理

## 代理服务器推荐

如果你需要配置代理访问Groq，可以使用：
- Clash/ClashX
- V2Ray
- Shadowsocks
- 本地HTTP代理服务器

确保代理地址和端口配置正确，例如：
```bash
LLM_PROXY=http://127.0.0.1:7890  # Clash默认端口