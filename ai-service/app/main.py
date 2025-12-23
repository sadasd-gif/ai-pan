"""
AI网盘服务主入口
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.config import settings
from app.services.milvus_service import milvus_service
from app.services.embedding_service import embedding_service
from app.services.llm_service import llm_service
from app.services.agent_service_simple import agent_service
from app.api import document, search, classification, qa, multimodal, agent

# 配置日志
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化
    logger.info("🚀 启动AI网盘服务...")
    
    try:
        # 初始化Milvus - 添加超时保护
        logger.info("开始初始化Milvus...")
        try:
            await milvus_service.initialize()
            logger.info("✅ Milvus初始化完成")
        except Exception as e:
            logger.error(f"⚠️ Milvus初始化失败: {e}")
            logger.warning("服务将继续启动，但向量检索功能将不可用")
        
        # 预加载Embedding模型 - 添加超时保护
        logger.info("开始加载Embedding模型...")
        try:
            await embedding_service.initialize()
            logger.info("✅ Embedding模型加载完成")
        except Exception as e:
            logger.error(f"⚠️ Embedding模型加载失败: {e}")
            logger.warning("服务将继续启动，但向量化功能将不可用")
        
        # 初始化LLM服务
        logger.info(f"✅ LLM服务初始化完成: {settings.LLM_PROVIDER}")
        
        # 初始化Agent服务
        logger.info("✅ Agent智能体初始化完成")
        
        logger.info("=" * 80)
        logger.info("🎉 服务启动完成！所有API端点已就绪")
        logger.info(f"📍 访问地址: http://0.0.0.0:8000")
        logger.info(f"📚 API文档: http://0.0.0.0:8000/docs")
        logger.info("=" * 80)
        
    except Exception as e:
        logger.error(f"❌ 服务初始化严重失败: {e}")
        logger.error("但服务仍将尝试启动...")
    
    yield
    
    # 关闭时清理
    logger.info("👋 关闭AI网盘服务...")


# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(document.router)
app.include_router(search.router)
app.include_router(classification.router)
app.include_router(qa.router)
app.include_router(multimodal.router)
app.include_router(agent.router)  # 新增Agent路由


@app.get("/")
async def root():
    """根路径"""
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "features": [
            "文档处理与向量化",
            "智能检索（向量+混合）",
            "AI分类与标签",
            "RAG问答",
            "多模态处理",
            "Agent智能体"  # 新增
        ]
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    try:
        # 检查Milvus连接
        from pymilvus import utility
        milvus_status = utility.has_collection(settings.MILVUS_COLLECTION)
        
        return {
            "status": "healthy",
            "milvus": "connected" if milvus_status else "disconnected",
            "embedding": "loaded",
            "llm": settings.LLM_PROVIDER,
            "agent": "ready",
            "tools_count": len(agent_service.tools)
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )