"""
Agent API路由 - 智能体对话接口
"""
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import logging

from app.services.agent_service_simple import agent_service
from app.services.agent_memory import agent_memory

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/agent", tags=["Agent智能体"])


# ==================== 请求模型 ====================

class ChatRequest(BaseModel):
    """对话请求"""
    message: str = Field(..., description="用户消息")
    session_id: str = Field(..., description="会话ID")
    account_id: int = Field(..., description="用户账号ID")
    stream: bool = Field(default=False, description="是否流式返回")


class TaskRequest(BaseModel):
    """任务执行请求"""
    task: str = Field(..., description="任务描述")
    account_id: int = Field(..., description="用户账号ID")
    context: Optional[Dict[str, Any]] = Field(default=None, description="额外上下文")


class BatchTaskRequest(BaseModel):
    """批量任务请求"""
    tasks: List[str] = Field(..., description="任务列表")
    account_id: int = Field(..., description="用户账号ID")


class SessionRequest(BaseModel):
    """会话请求"""
    session_id: str = Field(..., description="会话ID")
    account_id: int = Field(..., description="用户账号ID")


# ==================== API端点 ====================

@router.post("/chat")
async def chat(request: ChatRequest):
    """
    与Agent对话
    
    支持多轮对话，Agent会自动选择合适的工具来完成任务
    """
    try:
        logger.info(f"\n{'='*80}")
        logger.info(f"📨 [API] 接收到Agent对话请求")
        logger.info(f"  用户ID: {request.account_id}")
        logger.info(f"  会话ID: {request.session_id}")
        logger.info(f"  消息: {request.message}")
        logger.info(f"  流式: {request.stream}")
        logger.info(f"{'='*80}")
        
        logger.info(f"🔄 [API] 转发请求到Agent服务...")
        result = await agent_service.chat(
            account_id=request.account_id,
            session_id=request.session_id,
            message=request.message,
            stream=request.stream
        )
        
        logger.info(f"✅ [API] Agent对话完成")
        logger.info(f"  成功: {result.get('success', False)}")
        logger.info(f"  使用工具: {[t['tool'] for t in result.get('tools_used', [])]}")
        logger.info(f"  迭代次数: {result.get('iterations', 0)}")
        logger.info(f"{'='*80}\n")
        
        return result
        
    except Exception as e:
        logger.error(f"\n{'='*80}")
        logger.error(f"❌ [API] Agent对话失败")
        logger.error(f"  错误: {str(e)}")
        logger.error(f"{'='*80}\n", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    """
    流式对话
    
    返回Server-Sent Events (SSE)格式的流式响应
    """
    try:
        logger.info(f"💬 Agent流式对话: 用户={request.account_id}, 会话={request.session_id}")
        
        async def generate():
            try:
                async for chunk in agent_service._chat_stream(
                    request.account_id,
                    request.session_id,
                    {
                        "input": request.message,
                        "chat_history": agent_memory.get_conversation_context(
                            request.account_id, request.session_id
                        ),
                        "account_id": request.account_id
                    }
                ):
                    yield f"data: {chunk}\n\n"
            except Exception as e:
                logger.error(f"流式生成失败: {e}")
                yield f"data: {{\"type\":\"error\",\"error\":\"{str(e)}\"}}\n\n"
        
        return StreamingResponse(
            generate(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no"
            }
        )
        
    except Exception as e:
        logger.error(f"❌ 流式对话失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/task/execute")
async def execute_task(request: TaskRequest):
    """
    执行单个任务
    
    无需会话上下文，直接执行任务并返回结果
    """
    try:
        logger.info(f"🎯 执行任务: {request.task}")
        
        result = await agent_service.execute_task(
            account_id=request.account_id,
            task=request.task,
            context=request.context
        )
        
        return result
        
    except Exception as e:
        logger.error(f"❌ 任务执行失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/task/batch")
async def batch_execute(request: BatchTaskRequest):
    """
    批量执行任务
    
    按顺序执行多个任务
    """
    try:
        logger.info(f"📦 批量执行任务: {len(request.tasks)}个")
        
        results = await agent_service.batch_execute(
            account_id=request.account_id,
            tasks=request.tasks
        )
        
        return {
            "success": True,
            "total": len(request.tasks),
            "results": results
        }
        
    except Exception as e:
        logger.error(f"❌ 批量执行失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/session/history")
async def get_session_history(session_id: str, account_id: int, limit: int = 20):
    """
    获取会话历史
    
    返回指定会话的消息历史
    """
    try:
        history = agent_service.get_session_history(account_id, session_id, limit)
        
        return {
            "success": True,
            "session_id": session_id,
            "messages": history,
            "count": len(history)
        }
        
    except Exception as e:
        logger.error(f"❌ 获取历史失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/session/clear")
async def clear_session(request: SessionRequest):
    """
    清除会话
    
    删除指定会话的所有消息
    """
    try:
        agent_service.clear_session(request.account_id, request.session_id)
        
        return {
            "success": True,
            "message": "会话已清除"
        }
        
    except Exception as e:
        logger.error(f"❌ 清除会话失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/session/list")
async def list_sessions(account_id: int):
    """
    列出所有会话
    
    返回用户的所有会话列表
    """
    try:
        sessions = agent_service.list_sessions(account_id)
        
        return {
            "success": True,
            "sessions": sessions,
            "count": len(sessions)
        }
        
    except Exception as e:
        logger.error(f"❌ 获取会话列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/session/summary")
async def get_session_summary(session_id: str, account_id: int):
    """
    获取会话摘要
    
    返回会话的统计信息和摘要
    """
    try:
        summary = agent_service.get_session_summary(account_id, session_id)
        tool_stats = agent_service.get_tool_stats(account_id, session_id)
        
        return {
            "success": True,
            "session_id": session_id,
            "summary": summary,
            "tool_usage": tool_stats
        }
        
    except Exception as e:
        logger.error(f"❌ 获取摘要失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tools")
async def get_tools():
    """
    获取可用工具列表
    
    返回Agent可以使用的所有工具及其描述
    """
    try:
        tools = agent_service.get_available_tools()
        
        return {
            "success": True,
            "tools": tools,
            "count": len(tools)
        }
        
    except Exception as e:
        logger.error(f"❌ 获取工具列表失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """
    Agent服务健康检查
    """
    try:
        return {
            "status": "healthy",
            "service": "Agent",
            "tools_count": len(agent_service.tools)
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }


@router.post("/memory/save")
async def save_to_long_term(
    account_id: int,
    session_id: str,
    summary: str,
    key_points: List[str]
):
    """
    保存到长期记忆
    
    将重要信息保存到长期记忆中
    """
    try:
        agent_memory.save_to_long_term(account_id, session_id, summary, key_points)
        
        return {
            "success": True,
            "message": "已保存到长期记忆"
        }
        
    except Exception as e:
        logger.error(f"❌ 保存记忆失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/memory/long-term")
async def get_long_term_memory(account_id: int, limit: int = 5):
    """
    获取长期记忆
    
    返回用户的长期记忆列表
    """
    try:
        memories = agent_memory.get_long_term_memory(account_id, limit)
        
        return {
            "success": True,
            "memories": memories,
            "count": len(memories)
        }
        
    except Exception as e:
        logger.error(f"❌ 获取长期记忆失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/memory/search")
async def search_memory(account_id: int, query: str, limit: int = 3):
    """
    搜索记忆
    
    在长期记忆中搜索相关内容
    """
    try:
        memories = agent_memory.search_memory(account_id, query, limit)
        
        return {
            "success": True,
            "query": query,
            "memories": memories,
            "count": len(memories)
        }
        
    except Exception as e:
        logger.error(f"❌ 搜索记忆失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))