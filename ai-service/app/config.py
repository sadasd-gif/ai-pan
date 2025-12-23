"""
配置管理
"""
import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用配置"""
    
    # 基础配置
    APP_NAME: str = "AI NetDisk Service"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Milvus配置
    MILVUS_HOST: str = "localhost"
    MILVUS_PORT: int = 19530
    MILVUS_COLLECTION: str = "netdisk_files"
    MILVUS_DIM: int = 1024  # BGE-large-zh-v1.5维度
    
    # Embedding模型配置
    EMBEDDING_MODEL: str = "BAAI/bge-large-zh-v1.5"
    EMBEDDING_DIM: int = 1024
    EMBEDDING_DEVICE: str = "cuda"  # cuda或cpu
    EMBEDDING_BATCH_SIZE: int = 32
    
    # LLM配置
    LLM_PROVIDER: str = "openai"  # 改为openai（兼容Groq等免费API）
    LLM_MODEL: str = "Qwen/Qwen2.5-7B-Instruct"  # 默认模型
    LLM_TEMPERATURE: float = 0.7
    
    # 通义千问配置（已禁用）
    DASHSCOPE_API_KEY: str = "sk-3b160b80ebb84a9b96d02311a627f105"
    QWEN_MODEL: str = "qwen-plus"
    
    # OpenAI兼容API配置（支持Groq、SiliconFlow、DeepSeek等）
    OPENAI_API_KEY: str = ""  # 从.env读取
    OPENAI_BASE_URL: str = ""  # 从.env读取
    OPENAI_MODEL: str = ""  # 从.env读取（向后兼容，优先使用LLM_MODEL）
    
    # LLM专用代理配置（仅用于LLM API调用，不影响其他服务）
    # 格式: http://127.0.0.1:7890 或 socks5://127.0.0.1:1080
    LLM_PROXY: Optional[str] = None  # 示例: "http://127.0.0.1:33210"
    
    # 文档处理配置
    MAX_FILE_SIZE: int = 100 * 1024 * 1024  # 100MB
    CHUNK_SIZE: int = 1000  # 文本分块大小（优化：从500增加到1000）
    CHUNK_OVERLAP: int = 200  # 分块重叠（优化：从50增加到200）
    
    # OCR配置
    OCR_LANGUAGES: str = "chi_sim+eng"  # 中文简体+英文
    
    # 数据库配置
    MYSQL_HOST: str = "localhost"
    MYSQL_PORT: int = 3306
    MYSQL_USER: str = "root"
    MYSQL_PASSWORD: str = "2140"
    MYSQL_DATABASE: str = "dcloud_aipan"
    
    # Spring Boot服务配置
    SPRINGBOOT_URL: str = "http://localhost:9090"
    
    # Redis配置
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str = "2140"
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/ai-service.log"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# 全局配置实例
settings = Settings()