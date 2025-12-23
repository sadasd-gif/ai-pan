"""
多模态检索服务 - 支持图片、视频、音频等多种模态
"""
import os
from typing import List, Dict, Any, Optional
from loguru import logger

from app.services.llm_service import llm_service
from app.services.embedding_service import embedding_service

# 可选依赖
try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    logger.warning("PIL未安装，图片处理功能将受限")


class MultimodalService:
    """多模态检索服务"""
    
    def __init__(self):
        self.supported_image_types = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']
        self.supported_video_types = ['.mp4', '.avi', '.mov', '.mkv', '.flv']
        self.supported_audio_types = ['.mp3', '.wav', '.flac', '.aac', '.m4a']
    
    async def process_image(
        self,
        image_path: str,
        file_name: str
    ) -> Dict[str, Any]:
        """
        处理图片文件，提取特征和描述
        
        Args:
            image_path: 图片文件路径
            file_name: 文件名
            
        Returns:
            {
                "description": "图片描述",
                "tags": ["标签1", "标签2"],
                "text_content": "图片中的文字（OCR）",
                "embedding": [向量]
            }
        """
        try:
            logger.info(f"🖼️ 处理图片: {file_name}")
            
            # 1. 生成图片描述（使用视觉LLM）
            description = await self._generate_image_description(image_path, file_name)
            
            # 2. 提取图片中的文字（OCR）
            text_content = await self._extract_text_from_image(image_path)
            
            # 3. 生成标签
            tags = self._generate_tags(description, text_content, "image")
            
            # 4. 生成向量（基于描述和文字）
            combined_text = f"{description}\n{text_content}" if text_content else description
            embedding = embedding_service.encode_text(combined_text)
            
            result = {
                "description": description,
                "tags": tags,
                "text_content": text_content,
                "embedding": embedding.tolist() if hasattr(embedding, 'tolist') else embedding,
                "modality": "image"
            }
            
            logger.success(f"✅ 图片处理完成: {file_name}")
            return result
            
        except Exception as e:
            logger.error(f"❌ 图片处理失败: {e}")
            raise
    
    async def process_video(
        self,
        video_path: str,
        file_name: str
    ) -> Dict[str, Any]:
        """
        处理视频文件，提取关键帧和描述
        
        Args:
            video_path: 视频文件路径
            file_name: 文件名
            
        Returns:
            {
                "description": "视频描述",
                "tags": ["标签1", "标签2"],
                "key_frames": ["帧1描述", "帧2描述"],
                "transcript": "字幕/语音转文字",
                "embedding": [向量]
            }
        """
        try:
            logger.info(f"🎬 处理视频: {file_name}")
            
            # 1. 提取关键帧
            key_frames_desc = await self._extract_video_keyframes(video_path)
            
            # 2. 提取音频并转文字（如果有）
            transcript = await self._extract_video_transcript(video_path)
            
            # 3. 生成视频描述
            description = await self._generate_video_description(
                key_frames_desc, transcript, file_name
            )
            
            # 4. 生成标签
            tags = self._generate_tags(description, transcript, "video")
            
            # 5. 生成向量
            combined_parts = [description]
            if transcript:
                combined_parts.append(transcript)
            if key_frames_desc:
                combined_parts.append(' '.join(key_frames_desc))
            combined_text = '\n'.join(combined_parts)
            
            embedding = embedding_service.encode_text(combined_text)
            
            result = {
                "description": description,
                "tags": tags,
                "key_frames": key_frames_desc,
                "transcript": transcript,
                "embedding": embedding.tolist() if hasattr(embedding, 'tolist') else embedding,
                "modality": "video"
            }
            
            logger.success(f"✅ 视频处理完成: {file_name}")
            return result
            
        except Exception as e:
            logger.error(f"❌ 视频处理失败: {e}")
            raise
    
    async def process_audio(
        self,
        audio_path: str,
        file_name: str
    ) -> Dict[str, Any]:
        """
        处理音频文件，提取文字和特征
        
        Args:
            audio_path: 音频文件路径
            file_name: 文件名
            
        Returns:
            {
                "description": "音频描述",
                "tags": ["标签1", "标签2"],
                "transcript": "语音转文字",
                "embedding": [向量]
            }
        """
        try:
            logger.info(f"🎵 处理音频: {file_name}")
            
            # 1. 语音转文字
            transcript = await self._transcribe_audio(audio_path)
            
            # 2. 生成音频描述
            description = await self._generate_audio_description(transcript, file_name)
            
            # 3. 生成标签
            tags = self._generate_tags(description, transcript, "audio")
            
            # 4. 生成向量
            combined_text = f"{description}\n{transcript}" if transcript else description
            embedding = embedding_service.encode_text(combined_text)
            
            result = {
                "description": description,
                "tags": tags,
                "transcript": transcript,
                "embedding": embedding.tolist() if hasattr(embedding, 'tolist') else embedding,
                "modality": "audio"
            }
            
            logger.success(f"✅ 音频处理完成: {file_name}")
            return result
            
        except Exception as e:
            logger.error(f"❌ 音频处理失败: {e}")
            raise
    
    async def multimodal_search(
        self,
        query: str,
        modalities: Optional[List[str]] = None,
        account_id: Optional[int] = None,
        top_k: int = 10
    ) -> List[Dict[str, Any]]:
        """
        多模态检索
        
        Args:
            query: 查询文本
            modalities: 模态类型列表 ['image', 'video', 'audio', 'document']
            account_id: 用户ID
            top_k: 返回结果数量
            
        Returns:
            检索结果列表
        """
        try:
            logger.info(f"🔍 多模态检索: {query}, 模态: {modalities}")
            
            # 如果未指定模态，搜索所有类型
            if not modalities:
                modalities = ['image', 'video', 'audio', 'document']
            
            # 向量化查询
            query_embedding = embedding_service.encode_text(query)
            
            # 从Milvus检索
            from app.services.milvus_service import milvus_service
            
            results = await milvus_service.search_vectors(
                query_embedding=query_embedding,
                account_id=account_id,
                top_k=top_k * 2,  # 多检索一些用于过滤
                file_types=self._get_file_types_by_modalities(modalities)
            )
            
            # 过滤和排序
            filtered_results = []
            for result in results:
                file_type = result.get('file_type', '').lower()
                modality = self._get_modality_by_file_type(file_type)
                
                if modality in modalities:
                    result['modality'] = modality
                    filtered_results.append(result)
            
            # 返回top k结果
            return filtered_results[:top_k]
            
        except Exception as e:
            logger.error(f"❌ 多模态检索失败: {e}")
            return []
    
    def _get_file_types_by_modalities(self, modalities: List[str]) -> List[str]:
        """根据模态类型获取文件类型列表"""
        file_types = []
        
        if 'image' in modalities:
            file_types.extend(['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp'])
        if 'video' in modalities:
            file_types.extend(['mp4', 'avi', 'mov', 'mkv', 'flv'])
        if 'audio' in modalities:
            file_types.extend(['mp3', 'wav', 'flac', 'aac', 'm4a'])
        if 'document' in modalities:
            file_types.extend(['pdf', 'docx', 'txt', 'md'])
        
        return file_types
    
    def _get_modality_by_file_type(self, file_type: str) -> str:
        """根据文件类型判断模态"""
        file_type = file_type.lower()
        
        if file_type in ['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp']:
            return 'image'
        elif file_type in ['mp4', 'avi', 'mov', 'mkv', 'flv']:
            return 'video'
        elif file_type in ['mp3', 'wav', 'flac', 'aac', 'm4a']:
            return 'audio'
        else:
            return 'document'
    
    def _generate_tags(self, description: str, content: str, file_type: str) -> List[str]:
        """生成标签（同步方法）"""
        try:
            combined = f"{description}\n{content}" if content else description
            return llm_service.generate_tags(combined, file_type, file_type, max_tags=5)
        except Exception as e:
            logger.warning(f"标签生成失败: {e}")
            return [file_type]
    
    async def _generate_image_description(self, image_path: str, file_name: str) -> str:
        """生成图片描述"""
        try:
            if not PIL_AVAILABLE:
                return f"图片文件: {file_name}"
            
            # 获取图片基本信息
            with Image.open(image_path) as img:
                width, height = img.size
                format_name = img.format
                mode = img.mode
            
            # 使用LLM生成描述
            prompt = f"""这是一张图片文件，请用中文生成一个简短的描述。

图片信息:
- 文件名: {file_name}
- 尺寸: {width}x{height}
- 格式: {format_name}
- 颜色模式: {mode}

请生成一个50字以内的中文描述，描述可能的内容和用途："""
            
            description = await llm_service.generate(prompt, temperature=0.7, max_tokens=100)
            return description.strip()
            
        except Exception as e:
            logger.warning(f"图片描述生成失败: {e}")
            return f"图片文件: {file_name}"
    
    async def _extract_text_from_image(self, image_path: str) -> str:
        """从图片中提取文字（OCR）"""
        # 简化版本：返回空字符串
        # 生产环境应该使用Tesseract OCR或云服务
        return ""
    
    async def _extract_video_keyframes(self, video_path: str) -> List[str]:
        """提取视频关键帧描述"""
        # 简化版本：返回基本描述
        # 生产环境应该使用OpenCV提取关键帧
        return [f"视频文件: {os.path.basename(video_path)}"]
    
    async def _extract_video_transcript(self, video_path: str) -> str:
        """提取视频字幕/语音转文字"""
        # 简化版本：返回空字符串
        # 生产环境应该使用Whisper或云服务
        return ""
    
    async def _generate_video_description(
        self,
        key_frames: List[str],
        transcript: str,
        file_name: str
    ) -> str:
        """生成视频描述"""
        prompt = f"""这是一个视频文件，请用中文生成一个简短的描述。

视频信息:
- 文件名: {file_name}
- 关键帧: {', '.join(key_frames) if key_frames else '无'}
- 字幕内容: {transcript[:200] if transcript else '无'}

请生成一个50字以内的中文描述："""
        
        description = await llm_service.generate(prompt, temperature=0.7, max_tokens=100)
        return description.strip()
    
    async def _transcribe_audio(self, audio_path: str) -> str:
        """音频转文字"""
        # 简化版本：返回空字符串
        # 生产环境应该使用Whisper或云服务
        return ""
    
    async def _generate_audio_description(self, transcript: str, file_name: str) -> str:
        """生成音频描述"""
        prompt = f"""这是一个音频文件，请用中文生成一个简短的描述。

音频信息:
- 文件名: {file_name}
- 转录内容: {transcript[:200] if transcript else '无'}

请生成一个50字以内的中文描述："""
        
        description = await llm_service.generate(prompt, temperature=0.7, max_tokens=100)
        return description.strip()


# 全局实例
multimodal_service = MultimodalService()