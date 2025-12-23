"""
清空Milvus数据库
"""
from app.services.milvus_service import milvus_service
from loguru import logger


def clear_milvus():
    """清空Milvus数据库"""
    try:
        logger.info("🗑️ 开始清空Milvus数据库...")

        # 删除集合
        if milvus_service.collection:
            milvus_service.collection.drop()
            logger.info("✅ 集合已删除")

        # 重新创建集合
        milvus_service._create_collection()
        logger.success("✅ 集合已重新创建")

        logger.success("🎉 Milvus数据库已清空！")

    except Exception as e:
        logger.error(f"❌ 清空失败: {e}")


if __name__ == "__main__":
    clear_milvus()
