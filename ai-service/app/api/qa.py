"""
RAG问答API
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from loguru import logger
from pydantic import BaseModel
from typing import Optional, List, AsyncGenerator
import json

from app.services.rag_service import rag_service

router = APIRouter(prefix="/api/qa", tags=["RAG问答"])


class QuestionRequest(BaseModel):
    """问答请求模型"""
    question: str
    account_id: int
    use_hybrid_search: bool = True
    file_types: Optional[List[str]] = None
    stream: bool = False


@router.post("/ask")
async def ask_question(request: QuestionRequest):
    """
    RAG问答接口
    
    基于用户文档回答问题
    """
    try:
        logger.info(f"💬 收到问题: {request.question} (用户: {request.account_id})")
        
        if not request.question.strip():
            raise HTTPException(status_code=400, detail="问题不能为空")
        
        # 执行RAG问答
        result = await rag_service.answer_question(
            question=request.question,
            account_id=request.account_id,
            use_hybrid_search=request.use_hybrid_search,
            file_types=request.file_types,
            stream=False
        )
        
        logger.success(f"✅ 问答完成: {len(result.get('answer', ''))} 字符")
        
        return {
            "success": True,
            "question": request.question,
            "answer": result["answer"],
            "sources": result["sources"],
            "confidence": result["confidence"],
            "context_used": result["context_used"]
        }
    
    except Exception as e:
        logger.error(f"❌ 问答失败: {e}")
        raise HTTPException(status_code=500, detail=f"问答失败: {str(e)}")


@router.post("/ask/stream")
async def ask_question_stream(request: QuestionRequest):
    """
    流式RAG问答接口
    
    使用SSE实时返回生成的答案
    """
    try:
        logger.info(f"💬 收到流式问题: {request.question} (用户: {request.account_id})")
        
        if not request.question.strip():
            raise HTTPException(status_code=400, detail="问题不能为空")
        
        async def event_generator() -> AsyncGenerator[str, None]:
            """SSE事件生成器"""
            try:
                # 使用流式生成答案
                async for chunk in rag_service.answer_question_stream(
                    question=request.question,
                    account_id=request.account_id,
                    use_hybrid_search=request.use_hybrid_search,
                    file_types=request.file_types
                ):
                    # SSE格式: data: {json}\n\n
                    yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
                
                # 发送结束标记
                yield "data: [DONE]\n\n"
                
            except Exception as e:
                logger.error(f"❌ 流式生成失败: {e}")
                error_data = {
                    "type": "error",
                    "content": str(e)
                }
                yield f"data: {json.dumps(error_data, ensure_ascii=False)}\n\n"
        
        return StreamingResponse(
            event_generator(),
            media_type="text/event-stream; charset=utf-8",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no",  # 禁用nginx缓冲
                "Content-Type": "text/event-stream; charset=utf-8"
            }
        )
    
    except Exception as e:
        logger.error(f"❌ 流式问答失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))