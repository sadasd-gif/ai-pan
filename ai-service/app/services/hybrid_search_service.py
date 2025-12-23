"""
混合检索服务 - 结合向量检索和BM25关键词检索
Hybrid Search Service - Combining Vector Search and BM25 Keyword Search
"""
import jieba
from rank_bm25 import BM25Okapi
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class HybridSearchService:
    """混合检索服务类"""
    
    def __init__(self):
        """初始化混合检索服务"""
        self.bm25_index = None
        self.documents = []
        self.doc_ids = []
        
    def build_bm25_index(self, documents: List[Dict[str, Any]]):
        """
        构建BM25索引
        
        Args:
            documents: 文档列表，每个文档包含id和text字段
        """
        try:
            self.documents = documents
            self.doc_ids = [doc['id'] for doc in documents]
            
            # 使用jieba进行中文分词
            tokenized_corpus = []
            for doc in documents:
                text = doc.get('text', '')
                tokens = list(jieba.cut(text))
                tokenized_corpus.append(tokens)
            
            # 构建BM25索引
            self.bm25_index = BM25Okapi(tokenized_corpus)
            logger.info(f"BM25索引构建完成，文档数量: {len(documents)}")
            
        except Exception as e:
            logger.error(f"构建BM25索引失败: {str(e)}")
            raise
    
    def bm25_search(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """
        使用BM25进行关键词检索
        
        Args:
            query: 查询文本
            top_k: 返回top k个结果
            
        Returns:
            检索结果列表
        """
        try:
            if not self.bm25_index:
                logger.warning("BM25索引未构建")
                return []
            
            # 对查询进行分词
            query_tokens = list(jieba.cut(query))
            
            # 获取BM25分数
            scores = self.bm25_index.get_scores(query_tokens)
            
            # 获取top k结果
            top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]
            
            results = []
            for idx in top_indices:
                if scores[idx] > 0:  # 只返回分数大于0的结果
                    results.append({
                        'id': self.doc_ids[idx],
                        'score': float(scores[idx]),
                        'text': self.documents[idx].get('text', ''),
                        'metadata': self.documents[idx].get('metadata', {})
                    })
            
            return results
            
        except Exception as e:
            logger.error(f"BM25检索失败: {str(e)}")
            return []
    
    def reciprocal_rank_fusion(
        self,
        vector_results: List[Dict[str, Any]],
        bm25_results: List[Dict[str, Any]],
        k: int = 60
    ) -> List[Dict[str, Any]]:
        """
        使用RRF (Reciprocal Rank Fusion) 算法融合检索结果
        
        Args:
            vector_results: 向量检索结果
            bm25_results: BM25检索结果
            k: RRF参数，默认60
            
        Returns:
            融合后的结果列表
        """
        try:
            # 计算RRF分数
            rrf_scores = {}
            
            # 处理向量检索结果 (使用file_id)
            for rank, result in enumerate(vector_results, 1):
                doc_id = result.get('file_id') or result.get('id')
                if doc_id:
                    rrf_scores[doc_id] = rrf_scores.get(doc_id, 0) + 1 / (k + rank)
            
            # 处理BM25检索结果 (使用id)
            for rank, result in enumerate(bm25_results, 1):
                doc_id = result.get('id') or result.get('file_id')
                if doc_id:
                    rrf_scores[doc_id] = rrf_scores.get(doc_id, 0) + 1 / (k + rank)
            
            # 合并结果并排序
            all_docs = {}
            for result in vector_results + bm25_results:
                doc_id = result.get('file_id') or result.get('id')
                if doc_id and doc_id not in all_docs:
                    all_docs[doc_id] = result
            
            # 按RRF分数排序
            sorted_results = sorted(
                all_docs.values(),
                key=lambda x: rrf_scores.get(x.get('file_id') or x.get('id'), 0),
                reverse=True
            )
            
            # 添加融合分数
            for result in sorted_results:
                doc_id = result.get('file_id') or result.get('id')
                result['fusion_score'] = rrf_scores.get(doc_id, 0)
            
            return sorted_results
            
        except Exception as e:
            logger.error(f"RRF融合失败: {str(e)}")
            return []
    
    def weighted_fusion(
        self,
        vector_results: List[Dict[str, Any]],
        bm25_results: List[Dict[str, Any]],
        vector_weight: float = 0.5,
        bm25_weight: float = 0.5
    ) -> List[Dict[str, Any]]:
        """
        使用加权融合算法融合检索结果
        
        Args:
            vector_results: 向量检索结果
            bm25_results: BM25检索结果
            vector_weight: 向量检索权重
            bm25_weight: BM25检索权重
            
        Returns:
            融合后的结果列表
        """
        try:
            # 归一化分数
            def normalize_scores(results: List[Dict[str, Any]]) -> Dict[str, float]:
                if not results:
                    return {}
                
                scores = [r.get('score', 0) for r in results]
                max_score = max(scores) if scores else 1.0
                min_score = min(scores) if scores else 0.0
                score_range = max_score - min_score if max_score != min_score else 1.0
                
                normalized = {}
                for result in results:
                    doc_id = result.get('file_id') or result.get('id')
                    score = result.get('score', 0)
                    if doc_id:
                        normalized[doc_id] = (score - min_score) / score_range
                
                return normalized
            
            # 归一化两种检索的分数
            vector_scores = normalize_scores(vector_results)
            bm25_scores = normalize_scores(bm25_results)
            
            # 计算加权分数
            weighted_scores = {}
            all_doc_ids = set(vector_scores.keys()) | set(bm25_scores.keys())
            
            for doc_id in all_doc_ids:
                v_score = vector_scores.get(doc_id, 0)
                b_score = bm25_scores.get(doc_id, 0)
                weighted_scores[doc_id] = vector_weight * v_score + bm25_weight * b_score
            
            # 合并结果
            all_docs = {}
            for result in vector_results + bm25_results:
                doc_id = result.get('file_id') or result.get('id')
                if doc_id and doc_id not in all_docs:
                    all_docs[doc_id] = result
            
            # 按加权分数排序
            sorted_results = sorted(
                all_docs.values(),
                key=lambda x: weighted_scores.get(x.get('file_id') or x.get('id'), 0),
                reverse=True
            )
            
            # 添加融合分数
            for result in sorted_results:
                doc_id = result.get('file_id') or result.get('id')
                result['fusion_score'] = weighted_scores.get(doc_id, 0)
            
            return sorted_results
            
        except Exception as e:
            logger.error(f"加权融合失败: {str(e)}")
            return []
    
    def hybrid_search(
        self,
        query: str,
        vector_results: List[Dict[str, Any]],
        top_k: int = 10,
        fusion_method: str = 'rrf',
        vector_weight: float = 0.5,
        bm25_weight: float = 0.5,
        rrf_k: int = 60
    ) -> List[Dict[str, Any]]:
        """
        执行混合检索
        
        Args:
            query: 查询文本
            vector_results: 向量检索结果
            top_k: 返回top k个结果
            fusion_method: 融合方法，'rrf' 或 'weighted'
            vector_weight: 向量检索权重（仅用于weighted方法）
            bm25_weight: BM25检索权重（仅用于weighted方法）
            rrf_k: RRF参数（仅用于rrf方法）
            
        Returns:
            融合后的检索结果
        """
        try:
            # 执行BM25检索
            bm25_results = self.bm25_search(query, top_k=top_k * 2)
            
            # 根据融合方法进行结果融合
            if fusion_method == 'rrf':
                fused_results = self.reciprocal_rank_fusion(
                    vector_results,
                    bm25_results,
                    k=rrf_k
                )
            elif fusion_method == 'weighted':
                fused_results = self.weighted_fusion(
                    vector_results,
                    bm25_results,
                    vector_weight=vector_weight,
                    bm25_weight=bm25_weight
                )
            else:
                logger.warning(f"未知的融合方法: {fusion_method}，使用RRF")
                fused_results = self.reciprocal_rank_fusion(
                    vector_results,
                    bm25_results,
                    k=rrf_k
                )
            
            # 返回top k结果
            return fused_results[:top_k]
            
        except Exception as e:
            logger.error(f"混合检索失败: {str(e)}")
            return vector_results[:top_k]  # 失败时返回向量检索结果


# 全局实例
hybrid_search_service = HybridSearchService()
