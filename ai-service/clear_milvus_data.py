"""
清理Milvus向量数据库 - 删除所有数据
使用方法: python clear_milvus_data.py
"""
import sys
from pymilvus import connections, utility, Collection
from loguru import logger

def clear_milvus():
    """清理Milvus数据库"""
    try:
        # 连接到Milvus
        logger.info("🔌 连接到Milvus...")
        connections.connect(
            alias="default",
            host="localhost",
            port="19530"
        )
        logger.success("✅ 已连接到Milvus")
        
        # 获取所有collection
        collections = utility.list_collections()
        logger.info(f"📋 找到 {len(collections)} 个Collection: {collections}")
        
        if not collections:
            logger.info("✨ 数据库已经是空的")
            return
        
        # 删除每个collection
        for collection_name in collections:
            logger.info(f"🗑️ 删除Collection: {collection_name}")
            utility.drop_collection(collection_name)
            logger.success(f"✅ 已删除: {collection_name}")
        
        logger.success("🎉 Milvus数据库已清空！")
        
    except Exception as e:
        logger.error(f"❌ 清理失败: {e}")
        sys.exit(1)
    finally:
        connections.disconnect("default")
        logger.info("👋 已断开连接")

if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info("🧹 开始清理Milvus向量数据库")
    logger.info("=" * 60)
    
    # 确认操作
    confirm = input("\n⚠️  警告：此操作将删除所有向量数据，是否继续？(yes/no): ")
    if confirm.lower() != 'yes':
        logger.info("❌ 操作已取消")
        sys.exit(0)
    
    clear_milvus()