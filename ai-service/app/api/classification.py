"""
智能分类标签API
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import logging

from app.services.llm_service import llm_service
from app.services.document_processor import document_processor
from app.services.milvus_service import milvus_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/classification", tags=["智能分类"])


class ClassifyRequest(BaseModel):
    """分类请求"""
    file_id: str
    account_id: int
    file_url: str
    file_name: str
    file_type: str
    auto_tag: bool = True  # 是否自动生成标签


class ClassifyResponse(BaseModel):
    """分类响应"""
    file_id: str
    category: str
    sub_category: str
    tags: List[str]
    confidence: float
    summary: Optional[str] = None


class TagGenerateRequest(BaseModel):
    """标签生成请求"""
    content: str
    file_name: str
    file_type: str
    max_tags: int = 5


class SummaryRequest(BaseModel):
    """摘要生成请求"""
    file_id: str
    account_id: int
    file_url: str
    file_name: str
    file_type: str
    max_length: int = 200


class BatchClassifyRequest(BaseModel):
    """批量分类请求"""
    files: List[Dict[str, Any]]


@router.post("/classify", response_model=ClassifyResponse)
async def classify_file(request: ClassifyRequest):
    """
    智能分类文件
    
    功能:
    1. 提取文件内容
    2. 生成分类和标签
    3. 生成摘要(可选)
    4. 保存到数据库
    """
    try:
        logger.info(f"🔍 开始分类文件: {request.file_id}")
        
        # 1. 提取文件内容
        content = await document_processor.extract_text(
            request.file_url,
            request.file_type
        )
        
        if not content or len(content.strip()) < 10:
            raise HTTPException(
                status_code=400,
                detail="文件内容为空或过短，无法分类"
            )
        
        # 2. 智能分类
        classification = llm_service.classify_file(
            content=content,
            file_name=request.file_name,
            file_type=request.file_type
        )
        
        # 3. 生成标签(如果需要)
        if request.auto_tag:
            tags = llm_service.generate_tags(
                content=content,
                file_name=request.file_name,
                file_type=request.file_type
            )
            classification["tags"] = tags
        
        # 4. 生成摘要
        summary = None
        if len(content) > 200:
            summary = llm_service.generate_summary(content, max_length=200)
        
        logger.info(f"✅ 分类完成: {request.file_id} -> {classification['category']}/{classification['sub_category']}")
        
        return ClassifyResponse(
            file_id=request.file_id,
            category=classification["category"],
            sub_category=classification["sub_category"],
            tags=classification["tags"],
            confidence=classification.get("confidence", 0.8),
            summary=summary
        )
        
    except Exception as e:
        logger.error(f"❌ 分类失败: {e}")
        raise HTTPException(status_code=500, detail=f"分类失败: {str(e)}")


@router.post("/tags/generate")
async def generate_tags(request: TagGenerateRequest):
    """
    生成文件标签
    
    根据文件内容生成精准的分类标签
    """
    try:
        tags = llm_service.generate_tags(
            content=request.content,
            file_name=request.file_name,
            file_type=request.file_type,
            max_tags=request.max_tags
        )
        
        return {
            "success": True,
            "tags": tags,
            "count": len(tags)
        }
        
    except Exception as e:
        logger.error(f"❌ 标签生成失败: {e}")
        raise HTTPException(status_code=500, detail=f"标签生成失败: {str(e)}")


@router.post("/batch")
async def batch_classify(request: BatchClassifyRequest, background_tasks: BackgroundTasks):
    """
    批量分类文件
    
    异步处理多个文件的分类任务
    """
    try:
        task_id = f"batch_{len(request.files)}_{hash(str(request.files))}"
        
        # 添加后台任务
        background_tasks.add_task(
            _process_batch_classification,
            request.files
        )
        
        return {
            "success": True,
            "task_id": task_id,
            "file_count": len(request.files),
            "message": "批量分类任务已提交，正在后台处理"
        }
        
    except Exception as e:
        logger.error(f"❌ 批量分类失败: {e}")
        raise HTTPException(status_code=500, detail=f"批量分类失败: {str(e)}")


async def _process_batch_classification(files: List[Dict[str, Any]]):
    """处理批量分类任务"""
    for file_info in files:
        try:
            # 提取内容
            content = await document_processor.extract_text(
                file_info["file_url"],
                file_info["file_type"]
            )
            
            # 分类
            classification = llm_service.classify_file(
                content=content,
                file_name=file_info["file_name"],
                file_type=file_info["file_type"]
            )
            
            # 生成标签
            tags = llm_service.generate_tags(
                content=content,
                file_name=file_info["file_name"],
                file_type=file_info["file_type"]
            )
            
            logger.info(f"✅ 批量分类完成: {file_info['file_id']}")
            
        except Exception as e:
            logger.error(f"❌ 批量分类单个文件失败: {file_info.get('file_id')} - {e}")
            continue


@router.get("/categories")
async def get_categories():
    """
    获取所有分类类别
    
    返回系统支持的分类体系
    """
    return {
        "success": True,
        "categories": [
            {
                "name": "工作文档",
                "sub_categories": [
                    "项目方案", "技术文档", "会议记录", 
                    "报告总结", "合同协议", "其他"
                ]
            },
            {
                "name": "学习资料",
                "sub_categories": [
                    "课程笔记", "教材书籍", "论文文献",
                    "学习视频", "练习题库", "其他"
                ]
            },
            {
                "name": "生活娱乐",
                "sub_categories": [
                    "照片相册", "视频影音", "音乐歌曲",
                    "游戏资源", "旅游攻略", "其他"
                ]
            },
            {
                "name": "其他",
                "sub_categories": [
                    "临时文件", "未分类", "其他"
                ]
            }
        ]
    }


@router.get("/tags/popular")
async def get_popular_tags(limit: int = 20):
    """
    获取热门标签
    
    返回使用频率最高的标签
    """
    # TODO: 从数据库统计
    popular_tags = [
        "技术", "文档", "项目", "方案", "报告",
        "学习", "笔记", "教程", "视频", "图片",
        "工作", "会议", "总结", "计划", "资料",
        "代码", "设计", "产品", "运营", "市场"
    ]
    
    return {
        "success": True,
        "tags": popular_tags[:limit],
        "count": len(popular_tags[:limit])
    }


@router.post("/summary/generate")
async def generate_summary(request: SummaryRequest):
    """
    生成文档摘要
    
    从文件URL提取内容并生成摘要
    """
    try:
        logger.info(f"📝 开始生成摘要: {request.file_id}")
        
        # 1. 提取文件内容
        content = await document_processor.extract_text(
            request.file_url,
            request.file_type
        )
        
        if not content or len(content.strip()) < 10:
            raise HTTPException(
                status_code=400,
                detail="文件内容为空或过短，无法生成摘要"
            )
        
        # 2. 生成摘要
        summary = llm_service.generate_summary(content, max_length=request.max_length)
        
        logger.info(f"✅ 摘要生成完成: {request.file_id}")
        
        return {
            "success": True,
            "file_id": request.file_id,
            "summary": summary,
            "length": len(summary)
        }
        
    except Exception as e:
        logger.error(f"❌ 摘要生成失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"摘要生成失败: {str(e)}")