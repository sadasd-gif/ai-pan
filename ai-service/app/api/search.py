"""
智能检索API
"""
from fastapi import APIRouter, HTTPException
from loguru import logger
from typing import Optional
from pydantic import BaseModel

from app.models.schemas import SearchRequest, SearchResponse, SearchResult
from app.services.milvus_service import milvus_service
from app.services.embedding_service import embedding_service
from app.services.hybrid_search_service import hybrid_search_service

router = APIRouter(prefix="/api", tags=["智能检索"])


class HybridSearchRequest(BaseModel):
    """混合检索请求模型"""
    query: str
    account_id: int
    top_k: int = 10
    fusion_method: str = "rrf"
    vector_weight: float = 0.5
    bm25_weight: float = 0.5
    rrf_k: int = 60
    file_types: Optional[list] = None


@router.post("/search", response_model=SearchResponse)
async def search_documents(request: SearchRequest):
    """
    智能语义检索
    
    流程:
    1. 将查询文本向量化
    2. 在Milvus中检索相似向量
    3. 返回相关文档片段
    """
    try:
        logger.info(f"🔍 检索请求: {request.query} (用户: {request.account_id})")
        
        # 1. 向量化查询文本
        query_embedding = embedding_service.encode_text(request.query)
        
        # 2. 向量检索
        results = await milvus_service.search_vectors(
            query_embedding=query_embedding,
            account_id=request.account_id,
            top_k=request.top_k,
            file_types=request.file_types
        )
        
        # 3. 格式化结果
        search_results = [
            SearchResult(
                file_id=r["file_id"],
                file_name=r["file_name"],
                file_type=r["file_type"],
                chunk_index=r["chunk_index"],
                chunk_text=r["chunk_text"],
                score=r["score"],
                distance=r["distance"]
            )
            for r in results
        ]
        
        logger.success(f"✅ 检索完成: 找到 {len(search_results)} 条结果")
        
        return SearchResponse(
            success=True,
            query=request.query,
            results=search_results,
            total=len(search_results)
        )
    
    except Exception as e:
        logger.error(f"❌ 检索失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/test")
async def test_search():
    """测试检索功能"""
    return {
        "message": "检索API正常运行",
        "endpoint": "/api/search",
        "method": "POST"
    }


@router.post("/search/hybrid")
async def hybrid_search(request: HybridSearchRequest):
    """
    混合检索接口 - 结合向量检索和BM25关键词检索
    
    参数说明:
    - query: 查询文本
    - account_id: 用户ID
    - top_k: 返回结果数量，默认10
    - fusion_method: 融合方法，'rrf'(默认) 或 'weighted'
    - vector_weight: 向量检索权重，默认0.5 (仅weighted方法使用)
    - bm25_weight: BM25检索权重，默认0.5 (仅weighted方法使用)
    - rrf_k: RRF参数，默认60 (仅rrf方法使用)
    - file_types: 文件类型过滤，可选
    
    调用链路:
    1. 前端 -> Java后端 (/api/ai/search/hybrid)
    2. Java后端 -> Python FastAPI (/api/search/hybrid)
    3. Python执行混合检索并返回结果
    """
    try:
        logger.info(f"🔍 混合检索请求: {request.query} (用户: {request.account_id}, 方法: {request.fusion_method})")
        
        # 步骤1: 向量化查询文本
        query_embedding = embedding_service.encode_text(request.query)
        logger.debug(f"✅ 查询向量化完成")
        
        # 步骤2: 执行向量检索
        vector_results = await milvus_service.search_vectors(
            query_embedding=query_embedding,
            account_id=request.account_id,
            top_k=request.top_k * 2,  # 获取更多结果用于融合
            file_types=request.file_types
        )
        logger.info(f"📊 向量检索完成: {len(vector_results)} 条结果")
        
        # 步骤3: 获取用户所有文档用于BM25索引
        all_documents = await milvus_service.get_all_documents(
            account_id=request.account_id,
            file_types=request.file_types
        )
        logger.info(f"📚 获取文档完成: {len(all_documents)} 个文档")
        
        # 步骤4: 构建BM25索引
        if all_documents:
            hybrid_search_service.build_bm25_index(all_documents)
            logger.debug(f"✅ BM25索引构建完成")
        else:
            logger.warning("⚠️ 没有文档可用于BM25索引")
            # 如果没有文档，直接返回向量检索结果
            return {
                "success": True,
                "query": request.query,
                "results": vector_results[:request.top_k],
                "total": len(vector_results[:request.top_k]),
                "fusion_method": "vector_only",
                "message": "没有足够文档进行混合检索，仅返回向量检索结果"
            }
        
        # 步骤5: 执行混合检索
        hybrid_results = hybrid_search_service.hybrid_search(
            query=request.query,
            vector_results=vector_results,
            top_k=request.top_k,
            fusion_method=request.fusion_method,
            vector_weight=request.vector_weight,
            bm25_weight=request.bm25_weight,
            rrf_k=request.rrf_k
        )
        
        logger.success(f"✅ 混合检索完成: 返回 {len(hybrid_results)} 条结果")
        
        # 步骤6: 返回结果
        return {
            "success": True,
            "query": request.query,
            "results": hybrid_results,
            "total": len(hybrid_results),
            "fusion_method": request.fusion_method,
            "params": {
                "vector_weight": request.vector_weight,
                "bm25_weight": request.bm25_weight,
                "rrf_k": request.rrf_k
            }
        }
    
    except Exception as e:
        logger.error(f"❌ 混合检索失败: {e}")
        raise HTTPException(status_code=500, detail=f"混合检索失败: {str(e)}")