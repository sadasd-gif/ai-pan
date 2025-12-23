# 🚀 DCloud AIPan 环境配置指南

## 📋 需要的中间件

1. **MySQL 8.0** - 数据库
2. **Redis** - 缓存
3. **MinIO** (可选) - 对象存储

---

## ⚡ 快速开始（推荐使用Docker）

### 1️⃣ 安装 Docker Desktop

下载地址：https://www.docker.com/products/docker-desktop/

### 2️⃣ 启动所有服务

在项目根目录创建 `docker-compose.yml`：

```yaml
version: '3.8'

services:
  mysql:
    image: mysql:8.0
    container_name: dcloud-mysql
    restart: always
    ports:
      - "3306:3306"
    environment:
      MYSQL_ROOT_PASSWORD: wshen@163.com
      MYSQL_DATABASE: dcloud_aipan
      TZ: Asia/Shanghai
    volumes:
      - mysql-data:/var/lib/mysql
      - ./dcloud-aipan-master/sql:/docker-entrypoint-initdb.d
    command: --default-authentication-plugin=mysql_native_password

  redis:
    image: redis:7-alpine
    container_name: dcloud-redis
    restart: always
    ports:
      - "6379:6379"
    command: redis-server --requirepass 000415
    volumes:
      - redis-data:/data

  minio:
    image: minio/minio:latest
    container_name: dcloud-minio
    restart: always
    ports:
      - "9000:9000"
      - "9001:9001"
    environment:
      MINIO_ROOT_USER: minio_root
      MINIO_ROOT_PASSWORD: minio_123456
    volumes:
      - minio-data:/data
    command: server /data --console-address ":9001"

volumes:
  mysql-data:
  redis-data:
  minio-data:
```

### 3️⃣ 启动命令

```bash
# 启动所有服务
docker-compose up -d

# 查看运行状态
docker-compose ps

# 查看日志
docker-compose logs -f
```

### 4️⃣ 验证服务

```bash
# 验证MySQL
docker exec -it dcloud-mysql mysql -uroot -p'wshen@163.com' -e "SHOW DATABASES;"

# 验证Redis
docker exec -it dcloud-redis redis-cli -a 000415 ping

# 验证MinIO（浏览器访问）
# http://localhost:9001
# 用户名: minio_root
# 密码: minio_123456
```

---

## 🔧 手动安装方式

### MySQL 8.0

**Windows安装：**

1. 下载：https://dev.mysql.com/downloads/mysql/
2. 选择 MySQL Installer for Windows
3. 安装时设置：
   - Root密码：`wshen@163.com`
   - 端口：3306
   - 字符集：utf8mb4

**导入数据库：**

```bash
# 方式1：命令行
mysql -uroot -p'wshen@163.com' < dcloud-aipan-master/sql/init_database.sql

# 方式2：MySQL Workbench
# 打开 init_database.sql 文件并执行
```

### Redis

**Windows安装：**

1. 下载：https://github.com/tporadowski/redis/releases
2. 下载最新的 `Redis-x64-*.zip`
3. 解压到 `C:\Redis`
4. 编辑 `redis.windows.conf`：
   ```
   requirepass 000415
   ```
5. 启动：
   ```bash
   cd C:\Redis
   redis-server.exe redis.windows.conf
   ```

**验证Redis：**
```bash
redis-cli -a 000415
ping  # 应该返回 PONG
```

### MinIO (可选)

**简化方案：不安装MinIO**

如果暂时不想安装MinIO，可以修改配置文件注释掉MinIO配置：

编辑 `dcloud-aipan-master/src/main/resources/application-dev.yml`：

```yaml
# 注释掉这部分
# minio:
#   endpoint: http://192.168.127.131:9000
#   access-key: minio_root
#   access-secret: minio_123456
#   bucket-name: ai-pan
#   avatar-bucket-name: avatar
```

项目会自动使用本地文件存储。

---

## 🎯 启动项目

### 1. 确保服务运行

```bash
# 检查MySQL
netstat -an | findstr 3306

# 检查Redis
netstat -an | findstr 6379
```

### 2. 在IDEA中运行

1. 打开项目 `dcloud-aipan-master`
2. 等待Maven依赖下载完成
3. 找到 `DcloudAipanApplication.java`
4. 右键 -> Run 'DcloudAipanApplication'

### 3. 访问项目

- 项目地址：http://localhost:9090
- API文档：http://localhost:9090/doc.html

---

## 🧪 测试接口

### 使用默认管理员账号登录

```bash
curl -X POST http://localhost:9090/api/account/v1/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "admin123"
  }'
```

---

## ❓ 常见问题

### 1. MySQL连接失败

**错误：** `Access denied for user 'root'@'localhost'`

**解决：** 检查 `application-dev.yml` 中的密码是否正确

### 2. Redis连接失败

**错误：** `Could not connect to Redis`

**解决：** 
- 确认Redis已启动
- 检查密码是否为 `000415`

### 3. 端口被占用

**错误：** `Port 9090 is already in use`

**解决：** 修改 `application-dev.yml` 中的 `server.port`

### 4. 数据库表不存在

**解决：** 
```bash
# 重新导入SQL
mysql -uroot -p'wshen@163.com' < dcloud-aipan-master/sql/init_database.sql
```

---

## 🛑 停止服务

### Docker方式
```bash
docker-compose down
```

### 手动安装方式
- MySQL: 在服务管理器中停止 MySQL80 服务
- Redis: 关闭Redis窗口或任务管理器结束进程

---

## 📚 下一步

环境配置完成后，可以：
1. 注册新用户测试
2. 上传文件测试
3. 测试分享功能
4. 查看API文档了解所有接口

有问题随时问我！