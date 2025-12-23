"""
Agent记忆管理系统 - 短期记忆(会话) + 长期记忆(Redis/MySQL)
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import json
import logging
import redis
from pymilvus import Collection, connections

from app.config import settings

logger = logging.getLogger(__name__)


class AgentMemory:
    """Agent记忆管理器"""
    
    def __init__(self):
        """初始化记忆管理器"""
        self.redis_client = None
        self.short_term_memory = {}  # 短期记忆（会话级别）
        self._init_redis()
    
    def _init_redis(self):
        """初始化Redis连接（修复Python 3.13 + Redis 7兼容性）"""
        try:
            self.redis_client = redis.Redis(
                host="127.0.0.1",  # 强制IPv4，避免Python 3.13解析为::1
                port=settings.REDIS_PORT,
                db=settings.REDIS_DB,
                password=settings.REDIS_PASSWORD,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_keepalive=True,
                health_check_interval=30,
                protocol=2  # 强制RESP2协议，避免RESP3握手失败
            )
            self.redis_client.ping()
            logger.info("✅ Redis连接成功")
        except Exception as e:
            logger.warning(f"⚠️ Redis连接失败，使用内存存储: {e}")
            self.redis_client = None
    
    def get_session_key(self, account_id: int, session_id: str) -> str:
        """生成会话键"""
        return f"agent:session:{account_id}:{session_id}"
    
    def get_history_key(self, account_id: int) -> str:
        """生成历史记录键"""
        return f"agent:history:{account_id}"
    
    # ==================== 短期记忆（会话级别） ====================
    
    def add_message(self, account_id: int, session_id: str, role: str, content: str, 
                   metadata: Optional[Dict] = None):
        """添加消息到短期记忆"""
        message = {
            "role": role,  # user, assistant, system
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        
        session_key = self.get_session_key(account_id, session_id)
        
        # 内存存储
        if session_key not in self.short_term_memory:
            self.short_term_memory[session_key] = []
        self.short_term_memory[session_key].append(message)
        
        # Redis持久化
        if self.redis_client:
            try:
                self.redis_client.rpush(session_key, json.dumps(message, ensure_ascii=False))
                # 设置过期时间（24小时）
                self.redis_client.expire(session_key, 86400)
            except Exception as e:
                logger.error(f"Redis存储失败: {e}")
    
    def get_session_messages(self, account_id: int, session_id: str, 
                            limit: int = 10) -> List[Dict]:
        """获取会话消息历史"""
        session_key = self.get_session_key(account_id, session_id)
        
        # 优先从Redis读取
        if self.redis_client:
            try:
                messages = self.redis_client.lrange(session_key, -limit, -1)
                return [json.loads(msg) for msg in messages]
            except Exception as e:
                logger.error(f"Redis读取失败: {e}")
        
        # 从内存读取
        messages = self.short_term_memory.get(session_key, [])
        return messages[-limit:] if messages else []
    
    def clear_session(self, account_id: int, session_id: str):
        """清除会话记忆"""
        session_key = self.get_session_key(account_id, session_id)
        
        # 清除内存
        if session_key in self.short_term_memory:
            del self.short_term_memory[session_key]
        
        # 清除Redis
        if self.redis_client:
            try:
                self.redis_client.delete(session_key)
            except Exception as e:
                logger.error(f"Redis删除失败: {e}")
    
    def get_conversation_context(self, account_id: int, session_id: str, 
                                max_tokens: int = 2000) -> str:
        """获取对话上下文（用于LLM输入）"""
        messages = self.get_session_messages(account_id, session_id, limit=10)
        
        context = []
        total_length = 0
        
        # 从最新消息开始，逆序添加
        for msg in reversed(messages):
            msg_text = f"{msg['role']}: {msg['content']}\n"
            msg_length = len(msg_text)
            
            if total_length + msg_length > max_tokens:
                break
            
            context.insert(0, msg_text)
            total_length += msg_length
        
        return "\n".join(context)
    
    # ==================== 长期记忆（跨会话） ====================
    
    def save_to_long_term(self, account_id: int, session_id: str, 
                         summary: str, key_points: List[str]):
        """保存重要信息到长期记忆"""
        memory_item = {
            "session_id": session_id,
            "summary": summary,
            "key_points": key_points,
            "timestamp": datetime.now().isoformat()
        }
        
        history_key = self.get_history_key(account_id)
        
        if self.redis_client:
            try:
                # 使用有序集合存储，按时间戳排序
                score = datetime.now().timestamp()
                self.redis_client.zadd(
                    history_key,
                    {json.dumps(memory_item, ensure_ascii=False): score}
                )
                # 只保留最近100条
                self.redis_client.zremrangebyrank(history_key, 0, -101)
            except Exception as e:
                logger.error(f"长期记忆存储失败: {e}")
    
    def get_long_term_memory(self, account_id: int, limit: int = 5) -> List[Dict]:
        """获取长期记忆"""
        history_key = self.get_history_key(account_id)
        
        if self.redis_client:
            try:
                # 获取最近的记忆
                items = self.redis_client.zrevrange(history_key, 0, limit - 1)
                return [json.loads(item) for item in items]
            except Exception as e:
                logger.error(f"长期记忆读取失败: {e}")
        
        return []
    
    def search_memory(self, account_id: int, query: str, limit: int = 3) -> List[Dict]:
        """搜索相关记忆（简单关键词匹配）"""
        memories = self.get_long_term_memory(account_id, limit=20)
        
        # 简单的关键词匹配
        relevant = []
        for mem in memories:
            if query.lower() in mem.get("summary", "").lower():
                relevant.append(mem)
            elif any(query.lower() in kp.lower() for kp in mem.get("key_points", [])):
                relevant.append(mem)
        
        return relevant[:limit]
    
    # ==================== 工具使用记录 ====================
    
    def record_tool_usage(self, account_id: int, session_id: str, 
                         tool_name: str, tool_input: Dict, tool_output: str):
        """记录工具使用情况"""
        tool_record = {
            "tool_name": tool_name,
            "input": tool_input,
            "output": tool_output[:500],  # 限制输出长度
            "timestamp": datetime.now().isoformat()
        }
        
        # 添加到会话记忆
        self.add_message(
            account_id, session_id, "system",
            f"使用工具: {tool_name}",
            metadata=tool_record
        )
    
    def get_tool_usage_stats(self, account_id: int, session_id: str) -> Dict[str, int]:
        """获取工具使用统计"""
        messages = self.get_session_messages(account_id, session_id, limit=100)
        
        stats = {}
        for msg in messages:
            if msg.get("role") == "system" and "metadata" in msg:
                tool_name = msg["metadata"].get("tool_name")
                if tool_name:
                    stats[tool_name] = stats.get(tool_name, 0) + 1
        
        return stats
    
    # ==================== 会话管理 ====================
    
    def list_sessions(self, account_id: int) -> List[Dict]:
        """列出用户的所有会话"""
        if not self.redis_client:
            return []
        
        try:
            pattern = f"agent:session:{account_id}:*"
            sessions = []
            
            for key in self.redis_client.scan_iter(match=pattern):
                session_id = key.split(":")[-1]
                # 获取最后一条消息
                last_msg = self.redis_client.lindex(key, -1)
                if last_msg:
                    msg_data = json.loads(last_msg)
                    sessions.append({
                        "session_id": session_id,
                        "last_message": msg_data.get("content", "")[:50],
                        "last_time": msg_data.get("timestamp"),
                        "message_count": self.redis_client.llen(key)
                    })
            
            # 按时间排序
            sessions.sort(key=lambda x: x.get("last_time", ""), reverse=True)
            return sessions
            
        except Exception as e:
            logger.error(f"获取会话列表失败: {e}")
            return []
    
    def get_session_summary(self, account_id: int, session_id: str) -> str:
        """生成会话摘要"""
        messages = self.get_session_messages(account_id, session_id, limit=50)
        
        if not messages:
            return "空会话"
        
        # 统计信息
        user_msgs = sum(1 for m in messages if m.get("role") == "user")
        assistant_msgs = sum(1 for m in messages if m.get("role") == "assistant")
        
        # 提取关键主题（简单实现）
        topics = set()
        for msg in messages:
            if msg.get("role") == "user":
                # 提取前几个词作为主题
                words = msg.get("content", "").split()[:3]
                if words:
                    topics.add(" ".join(words))
        
        summary = f"消息数: {len(messages)} (用户: {user_msgs}, 助手: {assistant_msgs})\n"
        if topics:
            summary += f"主要话题: {', '.join(list(topics)[:3])}"
        
        return summary


# 全局记忆管理器实例
agent_memory = AgentMemory()