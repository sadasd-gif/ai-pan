"""
图片OCR和Vision AI服务 - 增强版
支持：PaddleOCR文字识别 + Groq Vision大模型图片理解
"""
import base64
import io
import os
from typing import Dict, Any, Optional, List, Tuple
from pathlib import Path
from loguru import logger

# 可选依赖
try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    logger.warning("PIL未安装")

try:
    from paddleocr import PaddleOCR
    PADDLEOCR_AVAILABLE = True
except ImportError:
    PADDLEOCR_AVAILABLE = False
    logger.warning("PaddleOCR未安装，OCR功能将受限")

try:
    import cv2
    import numpy as np
    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    logger.warning("OpenCV未安装")

from app.config import settings
from app.services.llm_service import llm_service
from app.services.embedding_service import embedding_service


class ImageOCRService:
    """图片OCR和Vision AI服务"""
    
    def __init__(self):
        self.ocr_engine = None
        self._init_ocr()
    
    def _init_ocr(self):
        """初始化OCR引擎"""
        if PADDLEOCR_AVAILABLE:
            try:
                # 初始化PaddleOCR (中英文混合识别)
                self.ocr_engine = PaddleOCR(
                    use_angle_cls=True,  # 启用文字方向检测
                    lang='ch',  # 中文模型(包含中英文)
                    use_gpu=settings.EMBEDDING_DEVICE == "cuda",
                    show_log=False
                )
                logger.info("✅ PaddleOCR初始化成功")
            except Exception as e:
                logger.error(f"❌ PaddleOCR初始化失败: {e}")
                self.ocr_engine = None
        else:
            logger.warning("⚠️ PaddleOCR未安装，OCR功能不可用")
    
    async def process_image_complete(
        self,
        image_path: str,
        file_id: str,
        account_id: int,
        file_name: str
    ) -> Dict[str, Any]:
        """
        完整处理图片：OCR + Vision描述 + 向量化
        
        Args:
            image_path: 图片文件路径或URL
            file_id: 文件ID
            account_id: 用户ID
            file_name: 文件名
            
        Returns:
            {
                "ocr_text": "OCR识别的文字",
                "vision_description": "AI生成的图片描述",
                "tags": ["标签1", "标签2"],
                "metadata": {...},
                "embedding": [向量],
                "searchable_content": "可搜索的文本内容"
            }
        """
        try:
            logger.info(f"🖼️ [Step 1/8] 开始完整处理图片: {file_name}")
            
            # 1. 下载图片(如果是URL)
            logger.info(f"📥 [Step 2/8] 下载图片...")
            local_image_path = await self._download_image_if_url(image_path)
            logger.info(f"✅ 图片路径: {local_image_path}")
            
            # 2. 提取图片元数据
            logger.info(f"🔍 [Step 3/8] 提取元数据...")
            metadata = self._extract_image_metadata(local_image_path)
            logger.info(f"✅ 元数据: {metadata}")
            
            # 3. OCR文字识别
            logger.info(f"📝 [Step 4/8] OCR文字识别...")
            ocr_text = await self.extract_text_ocr(local_image_path)
            logger.info(f"✅ OCR识别文字长度: {len(ocr_text)} 字符")
            
            # 4. Vision AI图片理解
            logger.info(f"👁️ [Step 5/8] 生成Vision描述...")
            vision_description = await self.generate_vision_description(
                local_image_path, file_name, ocr_text
            )
            logger.info(f"✅ Vision描述: {vision_description[:100]}...")
            
            # 5. 生成标签
            logger.info(f"🏷️ [Step 6/8] 生成标签...")
            tags = await self._generate_tags(vision_description, ocr_text)
            logger.info(f"✅ 生成标签: {tags}")
            
            # 6. 合并可搜索内容
            logger.info(f"📋 [Step 7/8] 构建可搜索内容...")
            searchable_content = self._build_searchable_content(
                vision_description, ocr_text, tags, metadata
            )
            logger.info(f"✅ 可搜索内容长度: {len(searchable_content)} 字符")
            
            # 7. 生成向量
            logger.info(f"🔢 [Step 7.5/8] 生成向量...")
            embedding = embedding_service.encode_text(searchable_content)
            logger.info(f"✅ 向量维度: {len(embedding)}")
            
            # 8. 存储到Milvus
            logger.info(f"💾 [Step 8/8] 存储到Milvus...")
            await self._store_to_milvus(
                file_id=file_id,
                account_id=account_id,
                embedding=embedding,
                searchable_content=searchable_content,
                metadata={
                    "file_name": file_name,
                    "ocr_text": ocr_text,
                    "vision_description": vision_description,
                    "tags": tags,
                    **metadata
                }
            )
            
            result = {
                "file_id": file_id,
                "account_id": account_id,
                "ocr_text": ocr_text,
                "vision_description": vision_description,
                "tags": tags,
                "metadata": metadata,
                "embedding": embedding.tolist() if hasattr(embedding, 'tolist') else embedding,
                "searchable_content": searchable_content,
                "modality": "image",
                "processing_status": "success"
            }
            
            logger.info(f"✅ 图片处理完成: {file_name}")
            return result
            
        except Exception as e:
            logger.error(f"❌ 图片处理失败: {e}", exc_info=True)
            raise
    
    async def extract_text_ocr(self, image_path: str) -> str:
        """
        使用PaddleOCR提取图片中的文字
        
        Args:
            image_path: 图片路径
            
        Returns:
            识别的文本内容
        """
        try:
            if not self.ocr_engine:
                logger.warning("OCR引擎未初始化")
                return ""
            
            # 执行OCR识别
            result = self.ocr_engine.ocr(image_path, cls=True)
            
            if not result or not result[0]:
                logger.info("未识别到文字")
                return ""
            
            # 提取文本(格式: [[[x1,y1],[x2,y2],[x3,y3],[x4,y4]], (text, confidence)])
            texts = []
            for line in result[0]:
                if line and len(line) >= 2:
                    text = line[1][0]  # 文本内容
                    confidence = line[1][1]  # 置信度
                    if confidence > 0.5:  # 只保留置信度>0.5的文本
                        texts.append(text)
            
            ocr_text = "\n".join(texts)
            logger.info(f"✅ OCR识别完成，共识别 {len(texts)} 行文字")
            return ocr_text
            
        except Exception as e:
            logger.error(f"❌ OCR识别失败: {e}")
            return ""
    
    async def generate_vision_description(
        self,
        image_path: str,
        file_name: str,
        ocr_text: Optional[str] = None
    ) -> str:
        """
        生成图片描述（国内API暂不支持Vision，使用基础描述+OCR）
        
        Args:
            image_path: 图片路径
            file_name: 文件名
            ocr_text: OCR识别的文字(可选)
            
        Returns:
            图片描述文本
        """
        try:
            logger.info("📝 使用基础描述模式（Vision API暂不可用）")
            # 国内API暂不支持Vision模型，直接使用基础描述+OCR
            return self._generate_basic_description(image_path, file_name, ocr_text)
            
        except Exception as e:
            logger.error(f"❌ 图片描述生成失败: {e}")
            return self._generate_basic_description(image_path, file_name, ocr_text)
    
    def _image_to_base64(self, image_path: str) -> str:
        """将图片转换为Base64编码"""
        try:
            with open(image_path, "rb") as image_file:
                return base64.b64encode(image_file.read()).decode('utf-8')
        except Exception as e:
            logger.error(f"图片Base64编码失败: {e}")
            raise
    
    def _build_vision_prompt(self, file_name: str, ocr_text: Optional[str]) -> str:
        """构建Vision API的提示词"""
        prompt = f"""请详细描述这张图片的内容。图片文件名是：{file_name}

请从以下角度进行描述：
1. 图片的主要内容和主题
2. 图片中的关键对象、人物或场景
3. 图片的用途和可能的应用场景
4. 图片的风格和特点

"""
        if ocr_text and ocr_text.strip():
            prompt += f"\n图片中识别到的文字内容：\n{ocr_text[:200]}\n\n请结合这些文字信息进行描述。"
        
        prompt += "\n\n请用中文回答，生成150字左右的详细描述。"
        return prompt
    
    def _generate_basic_description(
        self,
        image_path: str,
        file_name: str,
        ocr_text: Optional[str]
    ) -> str:
        """生成基础图片描述(不使用Vision API)"""
        try:
            if not PIL_AVAILABLE:
                return f"图片文件: {file_name}"
            
            with Image.open(image_path) as img:
                width, height = img.size
                format_name = img.format
                mode = img.mode
            
            desc_parts = [f"这是一张{format_name}格式的图片"]
            desc_parts.append(f"尺寸为{width}x{height}像素")
            
            if ocr_text and ocr_text.strip():
                desc_parts.append(f"图片中包含文字内容")
            
            return "，".join(desc_parts) + "。"
            
        except Exception as e:
            logger.error(f"基础描述生成失败: {e}")
            return f"图片文件: {file_name}"
    
    def _extract_image_metadata(self, image_path: str) -> Dict[str, Any]:
        """提取图片元数据"""
        metadata = {}
        
        try:
            if PIL_AVAILABLE:
                with Image.open(image_path) as img:
                    metadata["width"] = img.size[0]
                    metadata["height"] = img.size[1]
                    metadata["format"] = img.format
                    metadata["mode"] = img.mode
                    
                    # 提取EXIF信息
                    exif_data = img.getexif()
                    if exif_data:
                        metadata["has_exif"] = True
                        # 可以提取更多EXIF信息
            
            # 文件大小
            file_size = os.path.getsize(image_path)
            metadata["file_size"] = file_size
            metadata["file_size_mb"] = round(file_size / (1024 * 1024), 2)
            
        except Exception as e:
            logger.warning(f"提取元数据失败: {e}")
        
        return metadata
    
    async def _generate_tags(
        self,
        description: str,
        ocr_text: str
    ) -> List[str]:
        """生成标签"""
        try:
            logger.info(f"🏷️ 开始生成标签...")
            logger.info(f"  描述长度: {len(description)} 字符")
            logger.info(f"  OCR文字长度: {len(ocr_text)} 字符")
            
            combined_text = f"{description}\n{ocr_text}" if ocr_text else description
            
            # 使用LLM生成标签
            prompt = f"""基于以下内容，生成5-10个关键标签（中文）：

{combined_text[:500]}

要求：
1. 标签要简洁、准确
2. 包含主题、类别、关键元素
3. 每个标签2-4个字
4. 用逗号分隔

标签："""
            
            logger.info(f"  准备调用LLM生成标签...")
            response = await llm_service.generate(
                prompt,
                temperature=0.5,
                max_tokens=100
            )
            
            logger.info(f"  LLM响应: {response[:100]}...")
            
            # 解析标签
            tags = [tag.strip() for tag in response.split(',') if tag.strip()]
            logger.info(f"✅ 标签生成成功: {tags}")
            return tags[:10]  # 最多10个标签
            
        except Exception as e:
            error_msg = str(e)
            if "403" in error_msg or "Forbidden" in error_msg:
                logger.warning(f"⚠️ 标签生成API访问受限(403)，使用默认标签")
            else:
                logger.error(f"❌ 标签生成失败: {e}", exc_info=True)
            return ["图片", "图像"]
    
    def _build_searchable_content(
        self,
        description: str,
        ocr_text: str,
        tags: List[str],
        metadata: Dict[str, Any]
    ) -> str:
        """构建可搜索的文本内容"""
        parts = []
        
        # 1. Vision描述
        if description:
            parts.append(f"图片描述：{description}")
        
        # 2. OCR文字
        if ocr_text:
            parts.append(f"图片文字：{ocr_text}")
        
        # 3. 标签
        if tags:
            parts.append(f"标签：{', '.join(tags)}")
        
        # 4. 元数据摘要
        if metadata.get("width") and metadata.get("height"):
            parts.append(f"尺寸：{metadata['width']}x{metadata['height']}")
        
        return "\n".join(parts)
    
    async def _download_image_if_url(self, image_path: str) -> str:
        """如果是URL则下载图片，返回本地路径"""
        if image_path.startswith(('http://', 'https://')):
            import httpx
            import tempfile
            from urllib.parse import urlparse, unquote
            
            # 下载本地服务的图片不需要代理
            client_kwargs = {"timeout": 30.0}
            
            # 下载图片
            async with httpx.AsyncClient(**client_kwargs) as client:
                response = await client.get(image_path)
                response.raise_for_status()
                
                # 从URL中提取文件扩展名（忽略查询参数）
                parsed_url = urlparse(image_path)
                path_without_query = unquote(parsed_url.path)  # URL解码
                suffix = Path(path_without_query).suffix or '.jpg'
                
                # 确保后缀名合法且不超长
                if len(suffix) > 10 or not suffix.startswith('.'):
                    suffix = '.jpg'
                
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
                    tmp_file.write(response.content)
                    return tmp_file.name
        
        return image_path
    
    async def _store_to_milvus(
        self,
        file_id: str,
        account_id: int,
        embedding: Any,
        searchable_content: str,
        metadata: Dict[str, Any]
    ):
        """存储向量到Milvus"""
        try:
            from app.services.milvus_service import milvus_service
            
            # 转换embedding为列表格式
            if hasattr(embedding, 'tolist'):
                embedding_list = embedding.tolist()
            else:
                embedding_list = list(embedding)
            
            # 构建Milvus需要的数据格式
            data = [{
                "file_id": file_id,
                "account_id": account_id,
                "chunk_index": 0,  # 图片作为单个chunk
                "chunk_text": searchable_content[:2000],  # 限制长度
                "embedding": embedding_list,
                "file_name": metadata.get("file_name", "unknown"),
                "file_type": "image"
            }]
            
            await milvus_service.insert_vectors(data)
            
            logger.info(f"✅ 向量已存储到Milvus: file_id={file_id}")
            
        except Exception as e:
            logger.error(f"❌ 存储向量失败: {e}")
            # 不抛出异常，继续处理


# 全局实例
image_ocr_service = ImageOCRService()