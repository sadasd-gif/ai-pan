package net.xdclass.service;

import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;
import java.util.List;
import java.util.Map;

/**
 * AI服务接口
 */
public interface AIService {
    
    /**
     * 处理文档 - 提取内容并向量化
     */
    Mono<Map<String, Object>> processDocument(String fileId, Long accountId, 
                                               String fileUrl, String fileName, String fileType);
    
    /**
     * 语义搜索（向量检索）
     */
    Mono<Map<String, Object>> search(String query, Long accountId, Integer topK);
    
    /**
     * 混合检索（向量 + BM25关键词）
     */
    Mono<Map<String, Object>> hybridSearch(String query, Long accountId, Integer topK,
                                           String fusionMethod, Double alpha);
    
    /**
     * 删除文件向量
     */
    Mono<Map<String, Object>> deleteFileVectors(String fileId);
    
    /**
     * 获取文件向量信息
     */
    Mono<Map<String, Object>> getFileVectorInfo(String fileId);
    
    /**
     * 健康检查
     */
    Mono<Map<String, Object>> healthCheck();
    
    /**
     * 获取支持的文件格式
     */
    Mono<Map<String, Object>> getSupportedFormats();
    
    /**
     * 智能分类文件
     */
    Mono<Map<String, Object>> classifyFile(String fileId, Long accountId, 
                                           String fileUrl, String fileName, String fileType, Boolean autoTag);
    
    /**
     * 生成文件标签
     */
    Mono<Map<String, Object>> generateTags(String content, String fileName, String fileType, Integer maxTags);
    
    /**
     * 批量分类文件
     */
    Mono<Map<String, Object>> batchClassify(Map<String, Object> filesData);
    
    /**
     * 获取分类类别
     */
    Mono<Map<String, Object>> getCategories();
    
    /**
     * 获取热门标签
     */
    Mono<Map<String, Object>> getPopularTags(Integer limit);
    
    /**
     * 生成文档摘要
     */
    Mono<Map<String, Object>> generateSummary(Map<String, Object> request);
    
    /**
     * RAG问答
     */
    Mono<Map<String, Object>> askQuestion(Map<String, Object> request);
    
    /**
     * RAG流式问答
     */
    Mono<Flux<String>> askQuestionStream(Map<String, Object> request);
    
    /**
     * 多模态检索
     */
    Mono<Map<String, Object>> multimodalSearch(String query, Long accountId, 
                                               List<String> modalities, Integer topK);
    
    /**
     * 处理图片文件（简化版）
     */
    Mono<Map<String, Object>> processImage(String fileId, Long accountId,
                                           String fileUrl, String fileName);
    
    /**
     * 图片OCR + Vision AI完整处理
     */
    Mono<Map<String, Object>> processImageOCR(String fileId, Long accountId,
                                              String fileUrl, String fileName);
    
    /**
     * 处理视频文件
     */
    Mono<Map<String, Object>> processVideo(String fileId, Long accountId, 
                                           String fileUrl, String fileName);
    
    /**
     * 处理音频文件
     */
    Mono<Map<String, Object>> processAudio(String fileId, Long accountId, 
                                           String fileUrl, String fileName);
    
    /**
     * 获取支持的多模态类型
     */
    Mono<Map<String, Object>> getSupportedModalities();
    
    // ==================== Agent智能体接口 ====================
    
    /**
     * Agent对话
     */
    Mono<Map<String, Object>> agentChat(Map<String, Object> request);
    
    /**
     * Agent流式对话
     */
    Mono<Flux<String>> agentChatStream(Map<String, Object> request);
    
    /**
     * 执行单个任务
     */
    Mono<Map<String, Object>> agentExecuteTask(Map<String, Object> request);
    
    /**
     * 批量执行任务
     */
    Mono<Map<String, Object>> agentBatchExecute(Map<String, Object> request);
    
    /**
     * 获取会话历史
     */
    Mono<Map<String, Object>> agentGetSessionHistory(Long accountId, String sessionId, Integer limit);
    
    /**
     * 清除会话
     */
    Mono<Map<String, Object>> agentClearSession(Long accountId, String sessionId);
    
    /**
     * 列出所有会话
     */
    Mono<Map<String, Object>> agentListSessions(Long accountId);
    
    /**
     * 获取会话摘要
     */
    Mono<Map<String, Object>> agentGetSessionSummary(Long accountId, String sessionId);
    
    /**
     * 获取可用工具列表
     */
    Mono<Map<String, Object>> agentGetTools();
    
    /**
     * 保存到长期记忆
     */
    Mono<Map<String, Object>> agentSaveMemory(Map<String, Object> request);
    
    /**
     * 获取长期记忆
     */
    Mono<Map<String, Object>> agentGetLongTermMemory(Long accountId, Integer limit);
    
    /**
     * 搜索记忆
     */
    Mono<Map<String, Object>> agentSearchMemory(Long accountId, String query, Integer limit);
    
    /**
     * 复制文件向量（用于秒传）
     */
    Mono<Map<String, Object>> duplicateFileVectors(String originalFileId, Long newAccountId, String newAccountFileId);
}