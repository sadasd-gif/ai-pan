# Redis连接问题调试信息

## 问题描述
Python redis客户端连接Redis容器时报错: `Connection closed by server`

## 环境信息
- Redis容器: `dcloud-redis` (redis:7-alpine, 版本7.4.7)
- Python: 3.13.5
- redis-py: 4.6.0 (已从5.2.0降级)
- Redis密码: 2140
- Redis ACL: user default on sanitize-payload #920a6421f4b7573cfb0d0fb8d61252665275d0b97bc18683638dee3e8a015f01 ~* &* +@all

## Redis连接测试结果

### 使用redis-cli测试(成功):
```bash
docker exec dcloud-redis redis-cli -a 2140 ping
# 输出: PONG

docker exec dcloud-redis redis-cli -a 2140 AUTH 2140
# 输出: OK

docker exec dcloud-redis redis-cli -a 2140 CONFIG GET requirepass
# 输出: requirepass 2140
```

### 使用Python redis客户端测试(失败):
所有连接方式都失败，错误相同: `Connection closed by server`

测试的连接方式:
1. 基本连接: `Redis(host="localhost", port=6379, password="2140", decode_responses=True)`
2. 添加用户名: `Redis(host="localhost", port=6379, username="default", password="2140")`
3. 不使用decode_responses: `Redis(host="localhost", port=6379, password="2140")`
4. 添加超时参数: socket_connect_timeout=5, socket_timeout=5
5. 添加keepalive: socket_keepalive=True, health_check_interval=30

## 相关代码文件

### 1. 配置文件: ai-service/app/config.py
```python
class Settings(BaseSettings):
    # Redis配置
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str = "2140"
```

### 2. Redis初始化代码: ai-service/app/services/agent_memory.py
```python
def _init_redis(self):
    """初始化Redis连接"""
    try:
        self.redis_client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            password=settings.REDIS_PASSWORD,
            decode_responses=True,
            socket_connect_timeout=5,
            socket_keepalive=True,
            health_check_interval=30
        )
        self.redis_client.ping()
        logger.info("✅ Redis连接成功")
    except Exception as e:
        logger.warning(f"⚠️ Redis连接失败，使用内存存储: {e}")
        self.redis_client = None
```

### 3. Redis使用示例: ai-service/app/services/agent_memory.py
```python
def add_message(self, account_id: int, session_id: str, role: str, content: str, 
               metadata: Optional[Dict] = None):
    """添加消息到短期记忆"""
    message = {
        "role": role,
        "content": content,
        "timestamp": datetime.now().isoformat(),
        "metadata": metadata or {}
    }
    
    session_key = self.get_session_key(account_id, session_id)
    
    # Redis持久化
    if self.redis_client:
        try:
            self.redis_client.rpush(session_key, json.dumps(message, ensure_ascii=False))
            self.redis_client.expire(session_key, 86400)  # 24小时过期
        except Exception as e:
            logger.error(f"Redis存储失败: {e}")
```

## 错误堆栈跟踪

```python
File "D:\dcloud-aipan-master\ai-service\venv\Lib\site-packages\redis\connection.py", line 719, in connect
  self.on_connect()
  ~~~~~~~~~~~~~~~^^
File "D:\dcloud-aipan-master\ai-service\venv\Lib\site-packages\redis\connection.py", line 763, in on_connect
  auth_response = self.read_response()
File "D:\dcloud-aipan-master\ai-service\venv\Lib\site-packages\redis\connection.py", line 882, in read_response
  response = self._parser.read_response(disable_decoding=disable_decoding)
File "D:\dcloud-aipan-master\ai-service\venv\Lib\site-packages\redis\connection.py", line 349, in read_response
  result = self._read_response(disable_decoding=disable_decoding)
File "D:\dcloud-aipan-master\ai-service\venv\Lib\site-packages\redis\connection.py", line 359, in _read_response
  raw = self._buffer.readline()
File "D:\dcloud-aipan-master\ai-service\venv\Lib\site-packages\redis\connection.py", line 262, in readline
  self._read_from_socket()
  ~~~~~~~~~~~~~~~~~~~~~~^^
File "D:\dcloud-aipan-master\ai-service\venv\Lib\site-packages\redis\connection.py", line 215, in _read_from_socket
  raise ConnectionError(SERVER_CLOSED_CONNECTION_ERROR)
redis.exceptions.ConnectionError: Connection closed by server.
```

关键点: 错误发生在`on_connect()` -> `auth_response = self.read_response()`
说明认证过程中服务器关闭了连接。

## 可能的原因分析

1. **Redis 7.4.7的ACL 2.0认证协议变化**
   - Redis 7引入了新的ACL系统和认证协议
   - redis-py 4.6.0可能不完全兼容新协议

2. **密码哈希问题**
   - ACL显示密码是哈希值: `#920a6421f4b7...`
   - Python客户端发送明文"2140"
   - 但redis-cli也是发送明文却成功了

3. **Python版本兼容性**
   - Python 3.13.5是最新版本
   - 可能存在socket或编码相关的兼容性问题

## 建议的修复方案

1. **重建Redis容器（最简单）**
```bash
docker stop dcloud-redis
docker rm dcloud-redis
docker run -d --name dcloud-redis -p 6379:6379 redis:6-alpine redis-server --requirepass 2140
```

2. **使用Redis Sentinel或Cluster模式**
   可能绕过ACL问题

3. **降级Python版本**
   尝试Python 3.11或3.10

4. **使用其他Redis客户端**
```bash
pip install hiredis
```
在连接时添加: `connection_class=redis.connection.HiredisConnection`

5. **禁用TLS/SSL检查**
   可能是安全连接问题

## 测试脚本

### test_redis_simple.py
```python
import redis

print("测试1: 使用password参数")
try:
    client = redis.Redis(
        host="localhost",
        port=6379,
        password="2140",
        decode_responses=True
    )
    print(f"PING: {client.ping()}")
    print("SUCCESS with password!")
except Exception as e:
    print(f"FAILED: {e}")

print("\n测试2: 使用username+password")
try:
    client = redis.Redis(
        host="localhost",
        port=6379,
        username="default",
        password="2140",
        decode_responses=True
    )
    print(f"PING: {client.ping()}")
    print("SUCCESS with username+password!")
except Exception as e:
    print(f"FAILED: {e}")
```

## 当前状态
- Agent系统已降级使用内存存储
- 所有功能正常工作
- 记忆不持久化（重启后丢失）