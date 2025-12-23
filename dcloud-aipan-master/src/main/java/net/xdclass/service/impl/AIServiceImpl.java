package net.xdclass.service.impl;

import lombok.extern.slf4j.Slf4j;
import net.xdclass.service.AIService;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;
import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

import java.time.Duration;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * AI服务实现类
 */
@Slf4j
@Service
public class AIServiceImpl implements AIService {
    
    private final WebClient webClient;
    private static final ParameterizedTypeReference<Map<String, Object>> MAP_TYPE = 
        new ParameterizedTypeReference<Map<String, Object>>() {};
    
    public AIServiceImpl(@Value("${ai.service.url}") String aiServiceUrl) {
        this.webClient = WebClient.builder()
            .baseUrl(aiServiceUrl)
            .defaultHeader(HttpHeaders.CONTENT_TYPE, MediaType.APPLICATION_JSON_VALUE)
            .build();
        
        log.info("✅ AI服务初始化完成: {}", aiServiceUrl);
    }
    
    @Override
    public Mono<Map<String, Object>> processDocument(String fileId, Long accountId, 
                                                      String fileUrl, String fileName, String fileType) {
        Map<String, Object> body = new HashMap<>();
        body.put("file_id", fileId);
        body.put("account_id", accountId);
        body.put("file_url", fileUrl);
        body.put("file_name", fileName);
        body.put("file_type", fileType);
        
        return webClient.post()
            .uri("/api/document/process")
            .bodyValue(body)
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofMinutes(5))
            .doOnSuccess(result -> log.info("✅ 文档处理成功: {}", fileId))
            .doOnError(error -> log.error("❌ 文档处理失败: {}", error.getMessage()));
    }
    
    @Override
    public Mono<Map<String, Object>> search(String query, Long accountId, Integer topK) {
        Map<String, Object> body = new HashMap<>();
        body.put("query", query);
        body.put("account_id", accountId);
        body.put("top_k", topK != null ? topK : 10);
        
        return webClient.post()
            .uri("/api/search")
            .bodyValue(body)
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofSeconds(30))
            .doOnSuccess(result -> log.info("🔍 向量检索完成: {}", query))
            .doOnError(error -> log.error("❌ 向量检索失败: {}", error.getMessage()));
    }
    
    @Override
    public Mono<Map<String, Object>> hybridSearch(String query, Long accountId, Integer topK,
                                                   String fusionMethod, Double alpha) {
        Map<String, Object> body = new HashMap<>();
        body.put("query", query);
        body.put("account_id", accountId);
        body.put("top_k", topK != null ? topK : 10);
        body.put("fusion_method", fusionMethod != null ? fusionMethod : "rrf");
        body.put("alpha", alpha != null ? alpha : 0.5);
        
        return webClient.post()
            .uri("/api/search/hybrid")
            .bodyValue(body)
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofSeconds(30))
            .doOnSuccess(result -> log.info("🔍 混合检索完成: {}", query))
            .doOnError(error -> log.error("❌ 混合检索失败: {}", error.getMessage()));
    }
    
    @Override
    public Mono<Map<String, Object>> deleteFileVectors(String fileId) {
        return webClient.delete()
            .uri("/api/document/vectors/{fileId}", fileId)
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofSeconds(10))
            .doOnSuccess(result -> log.info("🗑️ 已删除文件向量: {}", fileId))
            .doOnError(error -> log.error("❌ 删除向量失败: {}", error.getMessage()));
    }
    
    @Override
    public Mono<Map<String, Object>> getFileVectorInfo(String fileId) {
        return webClient.get()
            .uri("/api/document/vectors/{fileId}", fileId)
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofSeconds(5));
    }
    
    @Override
    public Mono<Map<String, Object>> healthCheck() {
        return webClient.get()
            .uri("/health")
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofSeconds(5));
    }
    
    @Override
    public Mono<Map<String, Object>> getSupportedFormats() {
        return webClient.get()
            .uri("/api/document/supported-formats")
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofSeconds(5));
    }
    
    @Override
    public Mono<Map<String, Object>> classifyFile(String fileId, Long accountId, 
                                                   String fileUrl, String fileName, 
                                                   String fileType, Boolean autoTag) {
        Map<String, Object> body = new HashMap<>();
        body.put("file_id", fileId);
        body.put("account_id", accountId);
        body.put("file_url", fileUrl);
        body.put("file_name", fileName);
        body.put("file_type", fileType);
        body.put("auto_tag", autoTag != null ? autoTag : true);
        
        return webClient.post()
            .uri("/api/classification/classify")
            .bodyValue(body)
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofMinutes(2))
            .doOnSuccess(result -> log.info("🏷️ 文件分类成功: {}", fileId))
            .doOnError(error -> log.error("❌ 文件分类失败: {}", error.getMessage()));
    }
    
    @Override
    public Mono<Map<String, Object>> generateTags(String content, String fileName, 
                                                   String fileType, Integer maxTags) {
        Map<String, Object> body = new HashMap<>();
        body.put("content", content);
        body.put("file_name", fileName);
        body.put("file_type", fileType);
        body.put("max_tags", maxTags != null ? maxTags : 5);
        
        return webClient.post()
            .uri("/api/classification/tags/generate")
            .bodyValue(body)
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofSeconds(30))
            .doOnSuccess(result -> log.info("🏷️ 标签生成成功"))
            .doOnError(error -> log.error("❌ 标签生成失败: {}", error.getMessage()));
    }
    
    @Override
    public Mono<Map<String, Object>> batchClassify(Map<String, Object> filesData) {
        return webClient.post()
            .uri("/api/classification/batch")
            .bodyValue(filesData)
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofMinutes(10))
            .doOnSuccess(result -> log.info("📦 批量分类任务已提交"))
            .doOnError(error -> log.error("❌ 批量分类失败: {}", error.getMessage()));
    }
    
    @Override
    public Mono<Map<String, Object>> getCategories() {
        return webClient.get()
            .uri("/api/classification/categories")
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofSeconds(5));
    }
    
    @Override
    public Mono<Map<String, Object>> getPopularTags(Integer limit) {
        return webClient.get()
            .uri(uriBuilder -> uriBuilder
                .path("/api/classification/tags/popular")
                .queryParam("limit", limit != null ? limit : 20)
                .build())
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofSeconds(5));
    }
    
    @Override
    public Mono<Map<String, Object>> generateSummary(Map<String, Object> request) {
        return webClient.post()
            .uri("/api/classification/summary/generate")
            .bodyValue(request)
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofMinutes(2))
            .doOnSuccess(result -> log.info("📝 摘要生成成功"))
            .doOnError(error -> log.error("❌ 摘要生成失败: {}", error.getMessage()));
    }
    
    @Override
    public Mono<Map<String, Object>> askQuestion(Map<String, Object> request) {
        return webClient.post()
            .uri("/api/qa/ask")
            .bodyValue(request)
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofSeconds(60))
            .doOnSuccess(result -> log.info("💬 RAG问答成功"))
            .doOnError(error -> log.error("❌ RAG问答失败: {}", error.getMessage()));
    }

    @Override
    public Mono<Flux<String>> askQuestionStream(Map<String, Object> request) {
        log.info("🤖 开始流式问答");
        
        Flux<String> responseFlux = webClient.post()
            .uri("/api/qa/ask/stream")
            .bodyValue(request)
            .retrieve()
            .bodyToFlux(String.class)
            .doOnNext(chunk -> log.debug("📨 收到流式数据块: {}", chunk))
            .doOnComplete(() -> log.info("✅ 流式问答完成"))
            .doOnError(error -> log.error("❌ 流式问答失败: {}", error.getMessage()));
        
        return Mono.just(responseFlux);
    }
    
    @Override
    public Mono<Map<String, Object>> multimodalSearch(String query, Long accountId, 
                                                       List<String> modalities, Integer topK) {
        Map<String, Object> body = new HashMap<>();
        body.put("query", query);
        body.put("account_id", accountId);
        body.put("modalities", modalities);
        body.put("top_k", topK != null ? topK : 10);
        
        return webClient.post()
            .uri("/api/multimodal/search")
            .bodyValue(body)
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofSeconds(30))
            .doOnSuccess(result -> log.info("🔍 多模态检索完成: {}", query))
            .doOnError(error -> log.error("❌ 多模态检索失败: {}", error.getMessage()));
    }
    
    @Override
    public Mono<Map<String, Object>> processImage(String fileId, Long accountId,
                                                   String fileUrl, String fileName) {
        Map<String, Object> body = new HashMap<>();
        body.put("file_id", fileId);
        body.put("account_id", accountId);
        body.put("file_url", fileUrl);
        body.put("file_name", fileName);
        
        return webClient.post()
            .uri("/api/multimodal/process/image")
            .bodyValue(body)
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofMinutes(3))
            .doOnSuccess(result -> log.info("🖼️ 图片处理成功: {}", fileId))
            .doOnError(error -> log.error("❌ 图片处理失败: {}", error.getMessage()));
    }
    
    @Override
    public Mono<Map<String, Object>> processImageOCR(String fileId, Long accountId,
                                                      String fileUrl, String fileName) {
        Map<String, Object> body = new HashMap<>();
        body.put("file_id", fileId);
        body.put("account_id", accountId);
        body.put("file_path", fileUrl);  // Python API使用file_path参数
        body.put("file_name", fileName);
        
        return webClient.post()
            .uri("/api/multimodal/process/image-ocr")
            .bodyValue(body)
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofMinutes(5))  // OCR+Vision需要更长时间
            .doOnSuccess(result -> log.info("🖼️✅ 图片OCR+Vision处理成功: {}", fileId))
            .doOnError(error -> log.error("❌ 图片OCR处理失败: {}", error.getMessage()));
    }
    
    @Override
    public Mono<Map<String, Object>> processVideo(String fileId, Long accountId, 
                                                   String fileUrl, String fileName) {
        Map<String, Object> body = new HashMap<>();
        body.put("file_id", fileId);
        body.put("account_id", accountId);
        body.put("file_url", fileUrl);
        body.put("file_name", fileName);
        
        return webClient.post()
            .uri("/api/multimodal/process/video")
            .bodyValue(body)
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofMinutes(5))
            .doOnSuccess(result -> log.info("🎬 视频处理成功: {}", fileId))
            .doOnError(error -> log.error("❌ 视频处理失败: {}", error.getMessage()));
    }
    
    @Override
    public Mono<Map<String, Object>> processAudio(String fileId, Long accountId, 
                                                   String fileUrl, String fileName) {
        Map<String, Object> body = new HashMap<>();
        body.put("file_id", fileId);
        body.put("account_id", accountId);
        body.put("file_url", fileUrl);
        body.put("file_name", fileName);
        
        return webClient.post()
            .uri("/api/multimodal/process/audio")
            .bodyValue(body)
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofMinutes(3))
            .doOnSuccess(result -> log.info("🎵 音频处理成功: {}", fileId))
            .doOnError(error -> log.error("❌ 音频处理失败: {}", error.getMessage()));
    }
    
    @Override
    public Mono<Map<String, Object>> getSupportedModalities() {
        return webClient.get()
            .uri("/api/multimodal/supported-types")
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofSeconds(5));
    }
    
    // ==================== Agent智能体实现 ====================
    
    @Override
    public Mono<Map<String, Object>> agentChat(Map<String, Object> request) {
        log.info("📨 发送Agent对话请求: {}", request);
        return webClient.post()
            .uri("/api/agent/chat")
            .bodyValue(request)
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofMinutes(2))
            .doOnSuccess(result -> log.info("💬 Agent对话成功: {}", result))
            .doOnError(error -> {
                log.error("❌ Agent对话失败: {}", error.getMessage(), error);
            });
    }
    
    @Override
    public Mono<Flux<String>> agentChatStream(Map<String, Object> request) {
        log.info("🤖 开始Agent流式对话: {}", request);
        
        Flux<String> responseFlux = webClient.post()
            .uri("/api/agent/chat/stream")
            .bodyValue(request)
            .retrieve()
            .bodyToFlux(String.class)
            .doOnNext(chunk -> log.debug("📨 收到Agent流式数据: {}", chunk))
            .doOnComplete(() -> log.info("✅ Agent流式对话完成"))
            .doOnError(error -> log.error("❌ Agent流式对话失败: {}", error.getMessage(), error));
        
        return Mono.just(responseFlux);
    }
    
    @Override
    public Mono<Map<String, Object>> agentExecuteTask(Map<String, Object> request) {
        log.info("🎯 发送Agent任务执行请求: {}", request);
        return webClient.post()
            .uri("/api/agent/task/execute")
            .bodyValue(request)
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofMinutes(3))
            .doOnSuccess(result -> log.info("🎯 Agent任务执行成功: {}", result))
            .doOnError(error -> log.error("❌ Agent任务执行失败: {}", error.getMessage(), error));
    }
    
    @Override
    public Mono<Map<String, Object>> agentBatchExecute(Map<String, Object> request) {
        return webClient.post()
            .uri("/api/agent/task/batch")
            .bodyValue(request)
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofMinutes(10))
            .doOnSuccess(result -> log.info("📦 Agent批量任务执行成功"))
            .doOnError(error -> log.error("❌ Agent批量任务失败: {}", error.getMessage(), error));
    }
    
    @Override
    public Mono<Map<String, Object>> agentGetSessionHistory(Long accountId, String sessionId, Integer limit) {
        return webClient.get()
            .uri(uriBuilder -> uriBuilder
                .path("/api/agent/session/history")
                .queryParam("session_id", sessionId)
                .queryParam("account_id", accountId)
                .queryParam("limit", limit != null ? limit : 20)
                .build())
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofSeconds(10));
    }
    
    @Override
    public Mono<Map<String, Object>> agentClearSession(Long accountId, String sessionId) {
        Map<String, Object> body = new HashMap<>();
        body.put("session_id", sessionId);
        body.put("account_id", accountId);
        
        return webClient.method(org.springframework.http.HttpMethod.DELETE)
            .uri("/api/agent/session/clear")
            .bodyValue(body)
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofSeconds(10))
            .doOnSuccess(result -> log.info("🗑️ Agent会话已清除: {}", sessionId));
    }
    
    @Override
    public Mono<Map<String, Object>> agentListSessions(Long accountId) {
        return webClient.get()
            .uri(uriBuilder -> uriBuilder
                .path("/api/agent/session/list")
                .queryParam("account_id", accountId)
                .build())
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofSeconds(10));
    }
    
    @Override
    public Mono<Map<String, Object>> agentGetSessionSummary(Long accountId, String sessionId) {
        return webClient.get()
            .uri(uriBuilder -> uriBuilder
                .path("/api/agent/session/summary")
                .queryParam("session_id", sessionId)
                .queryParam("account_id", accountId)
                .build())
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofSeconds(10));
    }
    
    @Override
    public Mono<Map<String, Object>> agentGetTools() {
        return webClient.get()
            .uri("/api/agent/tools")
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofSeconds(5));
    }
    
    @Override
    public Mono<Map<String, Object>> agentSaveMemory(Map<String, Object> request) {
        return webClient.post()
            .uri("/api/agent/memory/save")
            .bodyValue(request)
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofSeconds(10))
            .doOnSuccess(result -> log.info("💾 Agent记忆已保存"));
    }
    
    @Override
    public Mono<Map<String, Object>> agentGetLongTermMemory(Long accountId, Integer limit) {
        return webClient.get()
            .uri(uriBuilder -> uriBuilder
                .path("/api/agent/memory/long-term")
                .queryParam("account_id", accountId)
                .queryParam("limit", limit != null ? limit : 5)
                .build())
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofSeconds(10));
    }
    
    @Override
    public Mono<Map<String, Object>> agentSearchMemory(Long accountId, String query, Integer limit) {
        return webClient.get()
            .uri(uriBuilder -> uriBuilder
                .path("/api/agent/memory/search")
                .queryParam("account_id", accountId)
                .queryParam("query", query)
                .queryParam("limit", limit != null ? limit : 3)
                .build())
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofSeconds(10));
    }
    
    @Override
    public Mono<Map<String, Object>> duplicateFileVectors(String originalFileId, Long newAccountId, String newAccountFileId) {
        Map<String, Object> body = new HashMap<>();
        body.put("original_file_id", originalFileId);
        body.put("new_account_id", newAccountId);
        body.put("new_account_file_id", newAccountFileId);
        
        return webClient.post()
            .uri("/api/document/duplicate-vectors")
            .bodyValue(body)
            .retrieve()
            .bodyToMono(MAP_TYPE)
            .timeout(Duration.ofSeconds(10))
            .doOnSuccess(result -> log.info("✅ 向量复制请求成功"))
            .doOnError(error -> log.error("❌ 向量复制请求失败: {}", error.getMessage()));
    }
}