"""
Milvus向量数据库服务
"""
from pymilvus import (
    connections,
    Collection,
    FieldSchema,
    CollectionSchema,
    DataType,
    utility
)
from typing import List, Dict, Optional
from loguru import logger

from app.config import settings


class MilvusService:
    """Milvus向量数据库服务类"""
    
    def __init__(self):
        self.collection_name = settings.MILVUS_COLLECTION
        self.collection: Optional[Collection] = None
        self.is_connected = False
    
    async def initialize(self):
        """初始化Milvus连接和Collection"""
        try:
            # 连接到Milvus
            connections.connect(
                alias="default",
                host=settings.MILVUS_HOST,
                port=settings.MILVUS_PORT
            )
            self.is_connected = True
            logger.info(f"✅ 已连接到Milvus: {settings.MILVUS_HOST}:{settings.MILVUS_PORT}")
            
            # 创建或加载Collection
            if not utility.has_collection(self.collection_name):
                self._create_collection()
            
            self.collection = Collection(self.collection_name)
            self.collection.load()
            logger.success(f"✅ Collection '{self.collection_name}' 已加载")
            
        except Exception as e:
            logger.error(f"❌ Milvus初始化失败: {e}")
            raise
    
    def _create_collection(self):
        """创建Collection Schema"""
        logger.info(f"📝 创建Collection: {self.collection_name}")
        
        fields = [
            FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
            FieldSchema(name="file_id", dtype=DataType.VARCHAR, max_length=100),
            FieldSchema(name="account_id", dtype=DataType.INT64),
            FieldSchema(name="chunk_index", dtype=DataType.INT32),
            FieldSchema(name="chunk_text", dtype=DataType.VARCHAR, max_length=2000),
            FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=settings.MILVUS_DIM),
            FieldSchema(name="file_name", dtype=DataType.VARCHAR, max_length=500),
            FieldSchema(name="file_type", dtype=DataType.VARCHAR, max_length=50),
        ]
        
        schema = CollectionSchema(
            fields=fields,
            description="文档向量存储",
            enable_dynamic_field=True
        )
        
        collection = Collection(
            name=self.collection_name,
            schema=schema
        )
        
        # 创建索引
        index_params = {
            "index_type": "HNSW",
            "metric_type": "COSINE",
            "params": {"M": 16, "efConstruction": 200}
        }
        collection.create_index(
            field_name="embedding",
            index_params=index_params
        )
        
        logger.success(f"✅ Collection '{self.collection_name}' 创建成功")
    
    async def insert_vectors(self, data: List[Dict]) -> int:
        """
        插入向量数据
        
        Args:
            data: 向量数据列表，每个元素包含:
                - file_id: 文件ID
                - account_id: 用户ID
                - chunk_index: 分块索引
                - chunk_text: 文本内容
                - embedding: 向量
                - file_name: 文件名
                - file_type: 文件类型
        
        Returns:
            插入的数据条数
        """
        if not data:
            return 0
        
        try:
            entities = [
                [d["file_id"] for d in data],
                [d["account_id"] for d in data],
                [d["chunk_index"] for d in data],
                [d["chunk_text"] for d in data],
                [d["embedding"] for d in data],
                [d["file_name"] for d in data],
                [d["file_type"] for d in data],
            ]
            
            insert_result = self.collection.insert(entities)
            self.collection.flush()
            
            logger.info(f"✅ 成功插入 {len(data)} 条向量数据")
            return len(data)
            
        except Exception as e:
            logger.error(f"❌ 向量插入失败: {e}")
            raise
    
    async def search_vectors(
        self,
        query_embedding: List[float],
        account_id: int,
        top_k: int = 10,
        file_types: Optional[List[str]] = None
    ) -> List[Dict]:
        """
        向量检索
        
        Args:
            query_embedding: 查询向量
            account_id: 用户ID（权限过滤）
            top_k: 返回结果数量
            file_types: 文件类型过滤
        
        Returns:
            检索结果列表
        """
        try:
            search_params = {
                "metric_type": "COSINE",
                "params": {"ef": 100}
            }
            
            # 构建过滤表达式
            expr = f"account_id == {account_id}"
            if file_types:
                types_str = ", ".join([f'"{t}"' for t in file_types])
                expr += f" && file_type in [{types_str}]"
            
            results = self.collection.search(
                data=[query_embedding],
                anns_field="embedding",
                param=search_params,
                limit=top_k,
                expr=expr,
                output_fields=["file_id", "chunk_text", "file_name", "file_type", "chunk_index"]
            )
            
            # 格式化结果
            formatted_results = []
            if results and len(results) > 0:
                for hit in results[0]:
                    formatted_results.append({
                        "file_id": hit.entity.get("file_id"),
                        "file_name": hit.entity.get("file_name"),
                        "file_type": hit.entity.get("file_type"),
                        "chunk_index": hit.entity.get("chunk_index"),
                        "chunk_text": hit.entity.get("chunk_text"),
                        "score": hit.score,
                        "distance": hit.distance
                    })
            
            logger.info(f"🔍 检索到 {len(formatted_results)} 条结果")
            return formatted_results
            
        except Exception as e:
            logger.error(f"❌ 向量检索失败: {e}")
            raise
    
    async def delete_by_file_id(self, file_id: str) -> bool:
        """
        删除文件的所有向量
        
        Args:
            file_id: 文件ID
        
        Returns:
            是否删除成功
        """
        try:
            expr = f'file_id == "{file_id}"'
            self.collection.delete(expr)
            self.collection.flush()
            logger.info(f"🗑️ 已删除文件 {file_id} 的向量数据")
            return True
        except Exception as e:
            logger.error(f"❌ 删除向量失败: {e}")
            return False
    
    def query(self, expr: str, output_fields: List[str] = None, limit: int = 16384) -> List[Dict]:
        """
        根据表达式查询向量数据（标量查询，不需要向量）
        
        Args:
            expr: 查询表达式，如 'account_id == 123'
            output_fields: 要返回的字段列表
            limit: 返回结果数量限制
        
        Returns:
            查询结果列表
        """
        try:
            if output_fields is None:
                output_fields = ["file_id", "file_name", "file_type", "chunk_text"]
            
            logger.info(f"🔍 执行Milvus query: {expr}")
            result = self.collection.query(
                expr=expr,
                output_fields=output_fields,
                limit=limit
            )
            logger.info(f"✅ Query返回 {len(result)} 条记录")
            return result
        except Exception as e:
            logger.error(f"❌ Milvus query失败: {e}")
            return []
    
    async def get_file_vector_count(self, file_id: str) -> int:
        """获取文件的向量数量"""
        try:
            expr = f'file_id == "{file_id}"'
            result = self.collection.query(
                expr=expr,
                output_fields=["id"]
            )
            return len(result)
        except Exception as e:
            logger.error(f"❌ 查询向量数量失败: {e}")
            return 0
    
    async def get_all_documents(
        self,
        account_id: int,
        file_types: Optional[List[str]] = None
    ) -> List[Dict]:
        """
        获取用户的所有文档（用于BM25索引构建）
        
        Args:
            account_id: 用户ID
            file_types: 文件类型过滤
        
        Returns:
            文档列表，每个文档包含id和text字段
        """
        try:
            # 构建过滤表达式
            expr = f"account_id == {account_id}"
            if file_types:
                types_str = ", ".join([f'"{t}"' for t in file_types])
                expr += f" && file_type in [{types_str}]"
            
            # 查询所有匹配的文档
            results = self.collection.query(
                expr=expr,
                output_fields=["file_id", "file_name", "chunk_text", "file_type", "chunk_index"],
                limit=10000  # 限制最大返回数量
            )
            
            # 格式化为BM25需要的格式
            documents = []
            for result in results:
                documents.append({
                    "id": result.get("file_id"),
                    "text": result.get("chunk_text", ""),
                    "metadata": {
                        "file_name": result.get("file_name"),
                        "file_type": result.get("file_type"),
                        "chunk_index": result.get("chunk_index")
                    }
                })
            
            logger.info(f"📚 获取到 {len(documents)} 个文档片段")
            return documents
            
        except Exception as e:
            logger.error(f"❌ 获取文档失败: {e}")
            return []
    
    async def close(self):
        """关闭连接"""
        if self.collection:
            self.collection.release()
        if self.is_connected:
            connections.disconnect("default")
            logger.info("👋 Milvus连接已关闭")


# 全局Milvus服务实例
milvus_service = MilvusService()