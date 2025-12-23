"""
RAG问答服务 - 基于检索增强生成的智能问答（优化版V2）
"""
from typing import List, Dict, Any, Optional
from loguru import logger

from app.services.milvus_service import milvus_service
from app.services.embedding_service import embedding_service
from app.services.hybrid_search_service import hybrid_search_service
from app.services.llm_service import llm_service


class RAGService:
    """RAG问答服务类（优化版V2）"""
    
    def __init__(self):
        # 优化1: 大幅增加检索数量和上下文长度
        self.max_context_length = 16000  # 从8000增加到16000
        self.top_k = 20  # 从10增加到20，检索更多相关片段
        self.min_score_threshold = 0.3  # 最低相似度阈值
    
    async def answer_question(
        self,
        question: str,
        account_id: int,
        use_hybrid_search: bool = True,
        file_types: Optional[List[str]] = None,
        stream: bool = False
    ) -> Dict[str, Any]:
        """
        回答用户问题（优化版）
        
        Args:
            question: 用户问题
            account_id: 用户ID
            use_hybrid_search: 是否使用混合检索
            file_types: 文件类型过滤
            stream: 是否流式返回
            
        Returns:
            问答结果
        """
        try:
            logger.info(f"💬 RAG问答: {question} (用户: {account_id})")
            
            # 1. 检索相关文档（优化：增加检索数量）
            relevant_docs = await self._retrieve_documents(
                question, account_id, use_hybrid_search, file_types
            )
            
            if not relevant_docs:
                return {
                    "answer": "抱歉，我在您的文档中没有找到相关信息。请确保已上传相关文档。",
                    "sources": [],
                    "confidence": 0.0,
                    "context_used": 0
                }
            
            # 2. 构建上下文（优化：智能分组和排序）
            context = self._build_enhanced_context(relevant_docs)
            
            # 3. 生成回答（优化：使用增强的prompt）
            answer = await self._generate_enhanced_answer(question, context, relevant_docs, stream)
            
            # 4. 提取引用来源
            sources = self._extract_sources(relevant_docs)
            
            logger.success(f"✅ RAG问答完成，使用了 {len(relevant_docs)} 个文档片段")
            
            return {
                "answer": answer,
                "sources": sources,
                "confidence": self._calculate_confidence(relevant_docs),
                "context_used": len(relevant_docs),
                "total_chars": len(context)
            }
            
        except Exception as e:
            logger.error(f"❌ RAG问答失败: {e}")
            raise
    
    async def answer_question_stream(
        self,
        question: str,
        account_id: int,
        use_hybrid_search: bool = True,
        file_types: Optional[List[str]] = None
    ):
        """
        流式回答用户问题（优化版）
        
        Args:
            question: 用户问题
            account_id: 用户ID
            use_hybrid_search: 是否使用混合检索
            file_types: 文件类型过滤
            
        Yields:
            流式返回的答案片段
        """
        try:
            logger.info(f"💬 RAG流式问答: {question} (用户: {account_id})")
            
            # 1. 检索相关文档
            relevant_docs = await self._retrieve_documents(
                question, account_id, use_hybrid_search, file_types
            )
            
            if not relevant_docs:
                yield {
                    "type": "answer",
                    "content": "抱歉，我在您的文档中没有找到相关信息。请确保已上传相关文档。"
                }
                yield {
                    "type": "sources",
                    "content": []
                }
            else:
                # 2. 构建增强上下文
                context = self._build_enhanced_context(relevant_docs)
                
                # 3. 流式生成回答
                full_answer = ""
                async for chunk in self._generate_enhanced_answer_stream(question, context, relevant_docs):
                    full_answer += chunk
                    yield {
                        "type": "answer",
                        "content": chunk
                    }
                
                # 4. 发送引用来源
                sources = self._extract_sources(relevant_docs)
                yield {
                    "type": "sources",
                    "content": sources
                }
                
                yield {
                    "type": "metadata",
                    "content": {
                        "context_used": len(relevant_docs),
                        "total_chars": len(context),
                        "confidence": self._calculate_confidence(relevant_docs)
                    }
                }
                
                logger.success(f"✅ RAG流式问答完成: {len(full_answer)} 字符")
            
        except Exception as e:
            logger.error(f"❌ RAG流式问答失败: {e}")
            yield {
                "type": "error",
                "content": str(e)
            }
    
    async def _retrieve_documents(
        self,
        question: str,
        account_id: int,
        use_hybrid_search: bool,
        file_types: Optional[List[str]]
    ) -> List[Dict[str, Any]]:
        """检索相关文档（优化版）"""
        try:
            # 向量化问题
            query_embedding = embedding_service.encode_text(question)
            
            if use_hybrid_search:
                # 优化：检索更多候选文档用于混合检索
                vector_results = await milvus_service.search_vectors(
                    query_embedding=query_embedding,
                    account_id=account_id,
                    top_k=self.top_k * 3,  # 检索3倍数量用于混合
                    file_types=file_types
                )
                
                all_documents = await milvus_service.get_all_documents(
                    account_id=account_id,
                    file_types=file_types
                )
                
                if all_documents:
                    hybrid_search_service.build_bm25_index(all_documents)
                    results = hybrid_search_service.hybrid_search(
                        query=question,
                        vector_results=vector_results,
                        top_k=self.top_k,
                        fusion_method='rrf'
                    )
                else:
                    results = vector_results[:self.top_k]
            else:
                # 仅使用向量检索
                results = await milvus_service.search_vectors(
                    query_embedding=query_embedding,
                    account_id=account_id,
                    top_k=self.top_k,
                    file_types=file_types
                )
            
            # 优化：过滤低分结果
            filtered_results = [
                r for r in results 
                if r.get('score', 0) >= self.min_score_threshold or r.get('fusion_score', 0) >= self.min_score_threshold
            ]
            
            logger.info(f"📚 检索到 {len(filtered_results)} 个高质量文档片段（原始: {len(results)}）")
            return filtered_results
            
        except Exception as e:
            logger.error(f"❌ 文档检索失败: {e}")
            return []
    
    def _build_enhanced_context(self, documents: List[Dict[str, Any]]) -> str:
        """构建增强上下文（优化版V2 - 片段编号从1开始）"""
        # 优化：按文件分组，保持文档连贯性
        file_groups = {}
        for doc in documents:
            file_id = doc.get('file_id', 'unknown')
            if file_id not in file_groups:
                file_groups[file_id] = []
            file_groups[file_id].append(doc)
        
        # 按chunk_index排序每个文件的片段
        for file_id in file_groups:
            file_groups[file_id].sort(key=lambda x: x.get('chunk_index', 0))
        
        # 构建上下文
        context_parts = []
        current_length = 0
        global_chunk_num = 1  # 全局片段编号，从1开始
        
        for file_id, docs in file_groups.items():
            file_name = docs[0].get('file_name', '未知文件')
            file_context = f"\n{'='*60}\n【文件: {file_name}】\n{'='*60}\n"
            
            for doc in docs:
                text = doc.get('chunk_text') or doc.get('text', '')
                score = doc.get('fusion_score') or doc.get('score', 0)
                
                # 优化V2：片段编号从1开始，使用全局编号
                chunk_text = f"\n[片段{global_chunk_num}] (相关度: {score:.2f})\n{text}\n"
                chunk_length = len(chunk_text)
                
                if current_length + chunk_length > self.max_context_length:
                    break
                
                file_context += chunk_text
                current_length += chunk_length
                global_chunk_num += 1
            
            context_parts.append(file_context)
            
            if current_length >= self.max_context_length:
                break
        
        return "\n".join(context_parts)
    
    async def _generate_enhanced_answer(
        self,
        question: str,
        context: str,
        documents: List[Dict[str, Any]],
        stream: bool = False
    ) -> str:
        """生成增强回答（优化版V2 - 强调格式和翻译）"""
        
        # 优化V2: 更强的Prompt，明确格式和翻译要求
        prompt = f"""你是一个专业的中文智能文档助手，擅长理解、分析和翻译文档内容。

【核心任务】
基于提供的文档片段，用流畅的中文全面、准确、详细地回答用户问题。

【文档信息】
- 共检索到 {len(documents)} 个相关文档片段
- 每个片段都标注了编号（如[片段1]、[片段2]）和相关度分数
- 文档可能来自多个文件，已按文件分组
- 文档内容可能是中文或英文

【重要指导原则】
1. **语言要求**: 必须用流畅、规范的中文回答，如果文档是英文，请翻译成中文
2. **全面性**: 综合所有文档片段的信息，不要遗漏重要内容
3. **连贯性**: 如果内容跨越多个片段，请整合成连贯、通顺的回答
4. **准确性**: 严格基于文档内容回答，不要编造信息
5. **完整性**: 对于翻译、总结等任务，尽可能提供完整结果
6. **格式规范**: 保持良好的段落结构，适当使用标点符号和换行

【特殊场景处理】
- 翻译任务: 整合所有相关片段，提供完整、流畅的中文翻译
- 查询任务: 从所有片段中查找并汇总信息，用中文清晰表达
- 总结任务: 综合所有片段，提供全面的中文总结
- 英文内容: 自动翻译成中文后再回答

【文档内容】
{context}

【用户问题】
{question}

【回答要求】
1. 必须用中文回答，保持语言流畅自然
2. 如果文档是英文，先理解内容，然后用中文表达
3. 直接回答问题，不要说"根据文档"、"文档中提到"等废话
4. 如果是翻译任务，给出完整、准确、流畅的中文翻译
5. 如果是查询任务，直接给出查询结果
6. 如果信息分散在多个片段，请整合后用连贯的中文表达
7. 重要信息可以标注来源，如"（见片段1）"
8. 保持良好的格式，适当分段，使用正确的标点符号
9. 如果确实无法完整回答，用中文说明具体缺少什么信息

请用流畅的中文开始回答："""
        
        # 优化3: 调整LLM生成参数，提高质量
        answer = await llm_service.generate(
            prompt, 
            stream=stream,
            temperature=0.7,  # 适度创造性
            max_tokens=2000,  # 增加最大token数
            top_p=0.9
        )
        return answer
    
    async def _generate_enhanced_answer_stream(
        self,
        question: str,
        context: str,
        documents: List[Dict[str, Any]]
    ):
        """流式生成增强回答（优化版V2）"""
        
        prompt = f"""你是一个专业的中文智能文档助手，擅长理解、分析和翻译文档内容。

【核心任务】
基于提供的文档片段，用流畅的中文全面、准确、详细地回答用户问题。

【文档信息】
- 共检索到 {len(documents)} 个相关文档片段
- 每个片段都标注了编号（如[片段1]、[片段2]）和相关度分数
- 文档可能来自多个文件，已按文件分组
- 文档内容可能是中文或英文

【重要指导原则】
1. **语言要求**: 必须用流畅、规范的中文回答，如果文档是英文，请翻译成中文
2. **全面性**: 综合所有文档片段的信息，不要遗漏重要内容
3. **连贯性**: 如果内容跨越多个片段，请整合成连贯、通顺的回答
4. **准确性**: 严格基于文档内容回答，不要编造信息
5. **完整性**: 对于翻译、总结等任务，尽可能提供完整结果
6. **格式规范**: 保持良好的段落结构，适当使用标点符号和换行

【特殊场景处理】
- 翻译任务: 整合所有相关片段，提供完整、流畅的中文翻译
- 查询任务: 从所有片段中查找并汇总信息，用中文清晰表达
- 总结任务: 综合所有片段，提供全面的中文总结
- 英文内容: 自动翻译成中文后再回答

【文档内容】
{context}

【用户问题】
{question}

【回答要求】
1. 必须用中文回答，保持语言流畅自然
2. 如果文档是英文，先理解内容，然后用中文表达
3. 直接回答问题，不要说"根据文档"、"文档中提到"等废话
4. 如果是翻译任务，给出完整、准确、流畅的中文翻译
5. 如果是查询任务，直接给出查询结果
6. 如果信息分散在多个片段，请整合后用连贯的中文表达
7. 重要信息可以标注来源，如"（见片段1）"
8. 保持良好的格式，适当分段，使用正确的标点符号
9. 如果确实无法完整回答，用中文说明具体缺少什么信息

请用流畅的中文开始回答："""
        
        # 使用LLM流式生成（带优化参数）
        async for chunk in llm_service.generate_stream(
            prompt,
            temperature=0.7,
            max_tokens=2000,
            top_p=0.9
        ):
            yield chunk
    
    def _extract_sources(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """提取引用来源（优化版）"""
        sources = []
        seen_files = set()
        
        for doc in documents:
            file_id = doc.get('file_id') or doc.get('id')
            file_name = doc.get('file_name', '未知文件')
            
            if file_id and file_id not in seen_files:
                sources.append({
                    "file_id": file_id,
                    "file_name": file_name,
                    "score": doc.get('fusion_score') or doc.get('score', 0),
                    "chunk_count": sum(1 for d in documents if (d.get('file_id') or d.get('id')) == file_id)
                })
                seen_files.add(file_id)
        
        # 按分数排序
        sources.sort(key=lambda x: x['score'], reverse=True)
        return sources
    
    def _calculate_confidence(self, documents: List[Dict[str, Any]]) -> float:
        """计算置信度（优化版）"""
        if not documents:
            return 0.0
        
        scores = [doc.get('fusion_score') or doc.get('score', 0) for doc in documents]
        
        # 优化：考虑top分数和平均分数
        top_score = max(scores) if scores else 0.0
        avg_score = sum(scores) / len(scores) if scores else 0.0
        
        # 综合置信度：70%看最高分，30%看平均分
        confidence = 0.7 * top_score + 0.3 * avg_score
        
        return min(confidence, 1.0)


# 全局实例
rag_service = RAGService()