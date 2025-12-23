"""
多模态检索API - 增强版
支持：图片OCR + Vision描述 + 可搜索
"""
from fastapi import APIRouter, HTTPException
from typing import List, Optional
from pydantic import BaseModel

from app.services.multimodal_service import multimodal_service
from app.services.image_ocr_service import image_ocr_service
from loguru import logger

router = APIRouter(prefix="/api/multimodal", tags=["多模态检索"])


class MultimodalSearchRequest(BaseModel):
    """多模态检索请求"""
    query: str
    modalities: Optional[List[str]] = None  # ['image', 'video', 'audio', 'document']
    account_id: int
    top_k: int = 10


class ImageProcessRequest(BaseModel):
    """图片处理请求"""
    file_path: str
    file_name: str


class ImageOCRRequest(BaseModel):
    """图片OCR+Vision处理请求"""
    file_id: str
    file_path: str  # 图片URL或本地路径
    file_name: str
    account_id: int


class VideoProcessRequest(BaseModel):
    """视频处理请求"""
    file_path: str
    file_name: str


class AudioProcessRequest(BaseModel):
    """音频处理请求"""
    file_path: str
    file_name: str


@router.post("/search")
async def multimodal_search(request: MultimodalSearchRequest):
    """
    多模态检索
    
    支持跨图片、视频、音频、文档的统一检索
    """
    try:
        logger.info(f"收到多模态检索请求: {request.query}")
        
        results = await multimodal_service.multimodal_search(
            query=request.query,
            modalities=request.modalities,
            account_id=request.account_id,
            top_k=request.top_k
        )
        
        return {
            "code": 0,
            "msg": "检索成功",
            "data": {
                "results": results,
                "total": len(results),
                "modalities": request.modalities or ['image', 'video', 'audio', 'document']
            }
        }
        
    except Exception as e:
        logger.error(f"多模态检索失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/process/image")
async def process_image(request: ImageProcessRequest):
    """
    处理图片文件（简化版）
    
    提取图片特征、描述、标签等
    """
    try:
        logger.info(f"处理图片: {request.file_name}")
        
        result = await multimodal_service.process_image(
            image_path=request.file_path,
            file_name=request.file_name
        )
        
        return {
            "code": 0,
            "msg": "图片处理成功",
            "data": result
        }
        
    except Exception as e:
        logger.error(f"图片处理失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/process/image-ocr")
async def process_image_ocr(request: ImageOCRRequest):
    """
    图片OCR + Vision AI完整处理
    
    功能：
    1. PaddleOCR文字识别
    2. Groq Vision AI图片理解
    3. 自动生成标签
    4. 向量化存储到Milvus
    5. 全文可搜索
    
    Returns:
        {
            "ocr_text": "识别的文字",
            "vision_description": "AI图片描述",
            "tags": ["标签1", "标签2"],
            "searchable_content": "可搜索内容",
            "metadata": {...}
        }
    """
    try:
        logger.info(f"🖼️ 图片OCR+Vision处理: {request.file_name}")
        
        result = await image_ocr_service.process_image_complete(
            image_path=request.file_path,
            file_id=request.file_id,
            account_id=request.account_id,
            file_name=request.file_name
        )
        
        return {
            "code": 0,
            "msg": "图片处理成功",
            "data": result
        }
        
    except Exception as e:
        logger.error(f"❌ 图片OCR处理失败: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ocr/extract")
async def extract_ocr_only(file_path: str):
    """
    仅执行OCR文字识别（不做Vision分析）
    
    适用于只需要提取文字的场景
    """
    try:
        logger.info(f"📝 仅OCR识别: {file_path}")
        
        ocr_text = await image_ocr_service.extract_text_ocr(file_path)
        
        return {
            "code": 0,
            "msg": "OCR识别成功",
            "data": {
                "ocr_text": ocr_text,
                "char_count": len(ocr_text)
            }
        }
        
    except Exception as e:
        logger.error(f"❌ OCR识别失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/process/video")
async def process_video(request: VideoProcessRequest):
    """
    处理视频文件
    
    提取关键帧、字幕、描述等
    """
    try:
        logger.info(f"处理视频: {request.file_name}")
        
        result = await multimodal_service.process_video(
            video_path=request.file_path,
            file_name=request.file_name
        )
        
        return {
            "code": 0,
            "msg": "视频处理成功",
            "data": result
        }
        
    except Exception as e:
        logger.error(f"视频处理失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/process/audio")
async def process_audio(request: AudioProcessRequest):
    """
    处理音频文件
    
    提取语音转文字、描述等
    """
    try:
        logger.info(f"处理音频: {request.file_name}")
        
        result = await multimodal_service.process_audio(
            audio_path=request.file_path,
            file_name=request.file_name
        )
        
        return {
            "code": 0,
            "msg": "音频处理成功",
            "data": result
        }
        
    except Exception as e:
        logger.error(f"音频处理失败: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/supported-types")
async def get_supported_types():
    """
    获取支持的文件类型
    """
    return {
        "code": 0,
        "msg": "成功",
        "data": {
            "image": ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'],
            "video": ['.mp4', '.avi', '.mov', '.mkv', '.flv'],
            "audio": ['.mp3', '.wav', '.flac', '.aac', '.m4a'],
            "document": ['.pdf', '.docx', '.txt', '.md', '.xlsx', '.pptx']
        }
    }