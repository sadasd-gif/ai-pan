"""
Pydantic数据模型
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class DocumentProcessRequest(BaseModel):
    """文档处理请求"""
    file_id: str = Field(..., description="文件ID")
    account_id: int = Field(..., description="用户ID")
    file_url: str = Field(..., description="文件URL")
    file_name: str = Field(..., description="文件名")
    file_type: str = Field(..., description="文件类型")


class DocumentProcessResponse(BaseModel):
    """文档处理响应"""
    success: bool
    file_id: str
    message: str
    chunk_count: Optional[int] = None
    vector_count: Optional[int] = None
    error: Optional[str] = None


class SearchRequest(BaseModel):
    """检索请求"""
    query: str = Field(..., description="查询文本")
    account_id: int = Field(..., description="用户ID")
    top_k: int = Field(default=10, ge=1, le=100, description="返回结果数量")
    file_types: Optional[List[str]] = Field(default=None, description="文件类型过滤")


class SearchResult(BaseModel):
    """检索结果"""
    file_id: str
    file_name: str
    file_type: str
    chunk_index: int
    chunk_text: str
    score: float
    distance: float


class SearchResponse(BaseModel):
    """检索响应"""
    success: bool
    query: str
    results: List[SearchResult]
    total: int


class FileVectorInfo(BaseModel):
    """文件向量信息"""
    file_id: str
    vector_count: int
    has_vector: bool


class ModelInfo(BaseModel):
    """模型信息"""
    model_name: str
    embedding_dim: int
    device: str
    is_loaded: bool


class HealthResponse(BaseModel):
    """健康检查响应"""
    status: str
    service: str
    milvus_connected: bool
    embedding_loaded: bool
    timestamp: datetime