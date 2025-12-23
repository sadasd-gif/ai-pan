"""
Embedding向量化服务
使用BGE-large-zh-v1.5中文Embedding模型
"""
from sentence_transformers import SentenceTransformer
from typing import List, Union
from loguru import logger
import torch
import os

from app.config import settings

# 配置HuggingFace镜像源
os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'


class EmbeddingService:
    """Embedding向量化服务类"""
    
    def __init__(self):
        self.model = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model_name = settings.EMBEDDING_MODEL
        self.embedding_dim = settings.MILVUS_DIM  # 使用MILVUS_DIM配置
    
    async def initialize(self):
        """初始化Embedding模型"""
        try:
            logger.info(f"📦 正在加载Embedding模型: {self.model_name}")
            logger.info(f"🖥️ 使用设备: {self.device}")
            logger.info("🌐 使用国内镜像下载模型: hf-mirror.com")
            
            # 加载模型（使用国内镜像，不需要代理）
            self.model = SentenceTransformer(
                self.model_name,
                device=self.device
            )
            
            # 测试模型
            test_text = "测试文本"
            test_embedding = self.model.encode(test_text)
            
            logger.success(f"✅ Embedding模型加载成功")
            logger.info(f"📊 向量维度: {len(test_embedding)}")
            
        except Exception as e:
            logger.error(f"❌ Embedding模型加载失败: {e}")
            logger.warning("💡 提示: 首次运行会自动下载模型，可能需要较长时间")
            raise
    
    def encode_text(self, text: str) -> List[float]:
        """
        将单个文本转换为向量
        
        Args:
            text: 输入文本
        
        Returns:
            向量列表
        """
        if not self.model:
            raise RuntimeError("Embedding模型未初始化")
        
        try:
            embedding = self.model.encode(
                text,
                convert_to_numpy=True,
                normalize_embeddings=True  # 归一化，适合余弦相似度
            )
            return embedding.tolist()
        except Exception as e:
            logger.error(f"❌ 文本向量化失败: {e}")
            raise
    
    def encode_texts(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        """
        批量将文本转换为向量
        
        Args:
            texts: 文本列表
            batch_size: 批处理大小
        
        Returns:
            向量列表
        """
        if not self.model:
            raise RuntimeError("Embedding模型未初始化")
        
        if not texts:
            return []
        
        try:
            logger.info(f"🔄 正在向量化 {len(texts)} 个文本块...")
            
            embeddings = self.model.encode(
                texts,
                batch_size=batch_size,
                convert_to_numpy=True,
                normalize_embeddings=True,
                show_progress_bar=len(texts) > 10  # 超过10个才显示进度条
            )
            
            logger.success(f"✅ 成功向量化 {len(texts)} 个文本块")
            return embeddings.tolist()
            
        except Exception as e:
            logger.error(f"❌ 批量向量化失败: {e}")
            raise
    
    def get_model_info(self) -> dict:
        """获取模型信息"""
        return {
            "model_name": self.model_name,
            "embedding_dim": self.embedding_dim,
            "device": self.device,
            "is_loaded": self.model is not None
        }


# 全局Embedding服务实例
embedding_service = EmbeddingService()