"""
文档处理API
"""
from fastapi import APIRouter, HTTPException, UploadFile, File
from loguru import logger
import httpx
import tempfile
import os

from app.models.schemas import (
    DocumentProcessRequest,
    DocumentProcessResponse,
    FileVectorInfo
)
from app.services.milvus_service import milvus_service
from app.services.embedding_service import embedding_service
from app.services.document_processor import document_processor

router = APIRouter(prefix="/api/document", tags=["文档处理"])


@router.post("/process", response_model=DocumentProcessResponse)
async def process_document(request: DocumentProcessRequest):
    """
    处理文档并建立向量索引
    
    流程:
    1. 从URL下载文件
    2. 解析文档提取文本
    3. 文本分块
    4. 向量化
    5. 存储到Milvus
    """
    try:
        logger.info(f"📥 开始处理文档: {request.file_name} (ID: {request.file_id})")
        
        # 1. 下载文件
        temp_file_path = await _download_file(request.file_url, request.file_name)
        
        try:
            # 2. 解析文档
            process_result = await document_processor.process_file(
                temp_file_path,
                request.file_type
            )
            
            if not process_result["success"]:
                raise HTTPException(
                    status_code=400,
                    detail=f"文档解析失败: {process_result.get('error')}"
                )
            
            chunks = process_result["chunks"]
            
            if not chunks:
                return DocumentProcessResponse(
                    success=True,
                    file_id=request.file_id,
                    message="文档为空，未生成向量",
                    chunk_count=0,
                    vector_count=0
                )
            
            # 3. 向量化
            logger.info(f"🔄 开始向量化 {len(chunks)} 个文本块...")
            embeddings = embedding_service.encode_texts(chunks)
            
            # 4. 准备Milvus数据
            vector_data = []
            for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                vector_data.append({
                    "file_id": request.file_id,
                    "account_id": request.account_id,
                    "chunk_index": idx,
                    "chunk_text": chunk[:2000],  # 限制长度
                    "embedding": embedding,
                    "file_name": request.file_name,
                    "file_type": request.file_type
                })
            
            # 5. 存储到Milvus
            vector_count = await milvus_service.insert_vectors(vector_data)
            
            logger.success(f"✅ 文档处理完成: {request.file_name}")
            
            return DocumentProcessResponse(
                success=True,
                file_id=request.file_id,
                message="文档处理成功",
                chunk_count=len(chunks),
                vector_count=vector_count
            )
            
        finally:
            # 清理临时文件
            if os.path.exists(temp_file_path):
                os.remove(temp_file_path)
                logger.info(f"🗑️ 已删除临时文件: {temp_file_path}")
    
    except Exception as e:
        logger.error(f"❌ 文档处理失败: {e}")
        logger.exception("完整错误堆栈:")  # 添加完整堆栈日志
        return DocumentProcessResponse(
            success=False,
            file_id=request.file_id,
            message="文档处理失败",
            error=str(e)
        )


@router.delete("/vectors/{file_id}")
async def delete_file_vectors(file_id: str):
    """删除文件的所有向量"""
    try:
        success = await milvus_service.delete_by_file_id(file_id)
        
        if success:
            return {"success": True, "message": f"已删除文件 {file_id} 的向量数据"}
        else:
            raise HTTPException(status_code=500, detail="删除失败")
    
    except Exception as e:
        logger.error(f"❌ 删除向量失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/vectors/{file_id}", response_model=FileVectorInfo)
async def get_file_vector_info(file_id: str):
    """获取文件的向量信息"""
    try:
        vector_count = await milvus_service.get_file_vector_count(file_id)
        
        return FileVectorInfo(
            file_id=file_id,
            vector_count=vector_count,
            has_vector=vector_count > 0
        )
    
    except Exception as e:
        logger.error(f"❌ 查询向量信息失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/supported-formats")
async def get_supported_formats():
    """获取支持的文件格式"""
    return {
        "formats": document_processor.get_supported_formats(),
        "total": len(document_processor.get_supported_formats())
    }


@router.post("/duplicate-vectors")
async def duplicate_file_vectors(request: dict):
    """
    复制文件向量（用于秒传）
    
    当用户秒传文件时，复制原文件的向量数据到新用户的account_id下
    """
    try:
        original_file_id = request.get("original_file_id")
        new_account_id = request.get("new_account_id")
        new_account_file_id = request.get("new_account_file_id")
        
        logger.info(f"📋 开始复制向量: 原文件={original_file_id}, 新用户={new_account_id}")
        
        # 查询原文件的向量数据
        original_vectors = milvus_service.query(
            expr=f"file_id == '{original_file_id}'",
            output_fields=["chunk_index", "chunk_text", "embedding", "file_name", "file_type"]
        )
        
        if not original_vectors:
            logger.warning(f"⚠️ 原文件没有向量数据: {original_file_id}")
            return {
                "success": True,
                "message": "原文件没有向量数据，无需复制",
                "copied_count": 0
            }
        
        logger.info(f"📊 找到 {len(original_vectors)} 条向量记录")
        
        # 构建新的向量数据（修改account_id和file_id）
        new_vectors = []
        for vec in original_vectors:
            new_vectors.append({
                "file_id": new_account_file_id,  # 使用新的account_file_id
                "account_id": new_account_id,     # 新用户ID
                "chunk_index": vec.get("chunk_index"),
                "chunk_text": vec.get("chunk_text"),
                "embedding": vec.get("embedding"),
                "file_name": vec.get("file_name"),
                "file_type": vec.get("file_type")
            })
        
        # 插入到Milvus
        count = await milvus_service.insert_vectors(new_vectors)
        
        logger.success(f"✅ 向量复制完成: 复制了 {count} 条记录")
        
        return {
            "success": True,
            "message": "向量复制成功",
            "copied_count": count
        }
        
    except Exception as e:
        logger.error(f"❌ 向量复制失败: {e}", exc_info=True)
        return {
            "success": False,
            "message": f"向量复制失败: {str(e)}",
            "copied_count": 0
        }


async def _download_file(url: str, filename: str) -> str:
    """
    从URL下载文件到临时目录
    
    Args:
        url: 文件URL
        filename: 文件名
    
    Returns:
        临时文件路径
    """
    try:
        logger.info(f"⬇️ 正在下载文件: {url}")
        logger.info(f"📝 文件名: {filename}")
        
        async with httpx.AsyncClient(timeout=300.0, follow_redirects=True) as client:
            response = await client.get(url)
            response.raise_for_status()
            
            logger.info(f"✅ HTTP下载成功，大小: {len(response.content)} 字节")
            
            # 创建临时文件 - 修复Windows文件名问题
            suffix = os.path.splitext(filename)[1]
            if not suffix:
                suffix = '.tmp'
            
            # 确保后缀名干净（只保留扩展名）
            suffix = suffix.split('?')[0]  # 移除URL参数
            
            logger.info(f"📄 临时文件后缀: {suffix}")
            
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix, mode='wb') as temp_file:
                temp_file.write(response.content)
                temp_path = temp_file.name
            
            logger.success(f"✅ 文件下载完成: {temp_path}")
            return temp_path
    
    except Exception as e:
        logger.error(f"❌ 文件下载失败: {e}")
        logger.exception("下载失败详细堆栈:")
        raise HTTPException(status_code=400, detail=f"文件下载失败: {str(e)}")