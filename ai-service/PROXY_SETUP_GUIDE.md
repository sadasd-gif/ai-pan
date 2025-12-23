# 代理配置指南 (Proxy Setup Guide)

## 问题说明

在中国大陆访问 Groq API 等国外服务时，可能会遇到 403 Forbidden 错误。这是由于网络限制导致的，需要通过代理访问。

## 解决方案

### 方法1: 配置环境变量（推荐）

在 `.env` 文件中添加代理配置：

```bash
# 代理配置（可选）
HTTP_PROXY=http://127.0.0.1:7890
HTTPS_PROXY=http://127.0.0.1:7890
```

**注意：** 
- 端口号需要根据你的代理软件实际端口修改
- 常见代理端口：
  - Clash: 7890
  - V2Ray: 10809
  - Shadowsocks: 1080 (socks5://127.0.0.1:1080)

### 方法2: 系统代理

如果使用 Clash 等代理工具：

1. 启动代理工具（Clash/V2Ray/Shadowsocks）
2. 开启"系统代理"模式
3. 在 `.env` 中配置代理地址

### 代理格式说明

支持的代理格式：
```bash
# HTTP代理
HTTP_PROXY=http://127.0.0.1:7890
HTTPS_PROXY=http://127.0.0.1:7890

# SOCKS5代理
HTTP_PROXY=socks5://127.0.0.1:1080
HTTPS_PROXY=socks5://127.0.0.1:1080

# 带认证的代理
HTTP_PROXY=http://username:password@proxy.example.com:8080
```

## 验证配置

配置代理后，重启 AI 服务：

```bash
cd ai-service
python -m app.main
```

查看日志，应该能看到：
```
🌐 使用代理配置: {'http://': 'http://127.0.0.1:7890', 'https://': 'http://127.0.0.1:7890'}
```

## 常见问题

### Q: 配置后仍然报 403 错误？

A: 检查以下几点：
1. 代理软件是否正在运行
2. 代理端口是否正确
3. 代理是否开启了"允许局域网连接"
4. 尝试在浏览器中访问 https://api.groq.com 测试代理是否生效

### Q: 不配置代理会怎样？

A: 系统会自动降级：
- ✅ OCR 文字识别仍然正常工作（本地 PaddleOCR）
- ⚠️ Vision AI 图片描述会降级为基础描述（使用图片元数据）
- ⚠️ 标签生成会使用默认标签
- ✅ 向量存储和搜索不受影响

### Q: 推荐使用哪种代理？

A: 推荐使用 Clash for Windows：
1. 界面友好，配置简单
2. 默认端口 7890
3. 支持规则分流，不影响国内网站访问

## 配置示例

### Clash for Windows

`.env` 配置：
```bash
HTTP_PROXY=http://127.0.0.1:7890
HTTPS_PROXY=http://127.0.0.1:7890
```

### V2RayN

`.env` 配置：
```bash
HTTP_PROXY=http://127.0.0.1:10809
HTTPS_PROXY=http://127.0.0.1:10809
```

### Shadowsocks

`.env` 配置：
```bash
HTTP_PROXY=socks5://127.0.0.1:1080
HTTPS_PROXY=socks5://127.0.0.1:1080
```

## 技术说明

代理支持已添加到以下服务：
- ✅ LLM 服务 (Groq API)
- ✅ Vision AI 服务 (图片理解)
- ✅ 图片下载 (MinIO URL)

所有 HTTP/HTTPS 请求都会通过配置的代理进行。