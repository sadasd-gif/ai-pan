package net.xdclass.controller;

import com.baomidou.mybatisplus.core.conditions.query.QueryWrapper;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.extern.slf4j.Slf4j;
import net.xdclass.component.StoreEngine;
import net.xdclass.config.MinioConfig;
import net.xdclass.interceptor.LoginInterceptor;
import net.xdclass.mapper.AccountFileMapper;
import net.xdclass.mapper.FileMapper;
import net.xdclass.model.AccountFileDO;
import net.xdclass.model.FileDO;
import net.xdclass.service.AIService;
import net.xdclass.service.AIClassificationService;
import net.xdclass.util.JsonData;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

import java.util.List;
import java.util.List;
import java.util.Map;
import java.util.concurrent.TimeUnit;

/**
 * AI智能助手控制器
 * 统一处理ThreadLocal在Reactor异步环境中的问题
 */
@Slf4j
@RestController
@RequestMapping("/api/ai/v1")
@Tag(name = "AI智能助手", description = "提供AI文档处理、智能检索等功能")
public class AIController {

    @Autowired
    private AIService aiService;
    
    @Autowired
    private AIClassificationService aiClassificationService;
    
    @Autowired
    private AccountFileMapper accountFileMapper;
    
    @Autowired
    private FileMapper fileMapper;
    
    @Autowired
    private StoreEngine fileStoreEngine;
    
    @Autowired
    private MinioConfig minioConfig;

    /**
     * 获取当前登录用户ID（立即捕获ThreadLocal值）
     */
    private Long getCurrentAccountId() {
        try {
            return LoginInterceptor.threadLocal.get() != null
                ? LoginInterceptor.threadLocal.get().getId()
                : null;
        } catch (Exception e) {
            log.error("❌ 获取用户信息失败: {}", e.getMessage());
            return null;
        }
    }
    
    /**
     * 获取文件的下载URL
     */
    private String getFileDownloadUrl(String fileId, Long accountId) {
        try {
            // 查询账号文件关系
            AccountFileDO accountFileDO = accountFileMapper.selectOne(
                new QueryWrapper<AccountFileDO>()
                    .eq("id", fileId)
                    .eq("account_id", accountId)
            );
            
            if (accountFileDO == null) {
                log.error("❌ 文件不存在: fileId={}, accountId={}", fileId, accountId);
                return null;
            }
            
            // 查询文件信息
            FileDO fileDO = fileMapper.selectById(accountFileDO.getFileId());
            if (fileDO == null) {
                log.error("❌ 文件记录不存在: fileId={}", accountFileDO.getFileId());
                return null;
            }
            
            // 生成预签名URL（有效期10分钟）
            String downloadUrl = fileStoreEngine.getDownloadUrl(
                minioConfig.getBucketName(),
                fileDO.getObjectKey(),
                10,
                TimeUnit.MINUTES
            );
            
            log.info("✅ 生成文件下载URL: fileId={}, url={}", fileId, downloadUrl);
            return downloadUrl;
            
        } catch (Exception e) {
            log.error("❌ 获取文件下载URL失败: {}", e.getMessage(), e);
            return null;
        }
    }

    /**
     * 处理文档并建立向量索引
     */
    @PostMapping("/document/process")
    @Operation(summary = "处理文档", description = "解析文档内容并建立向量索引")
    public Mono<JsonData> processDocument(@RequestBody Map<String, Object> request) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            log.error("❌ 用户未登录，无法处理文档");
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        String fileId = (String) request.getOrDefault("file_id", "");
        String fileName = (String) request.getOrDefault("file_name", "未知文件");
        String fileType = (String) request.getOrDefault("file_type", "");

        log.info("📄 开始处理文档: {} (用户: {}, 文件ID: {})", fileName, accountId, fileId);

        // 生成文件下载URL
        String fileUrl = getFileDownloadUrl(fileId, accountId);
        if (fileUrl == null) {
            log.error("❌ 无法获取文件下载URL: fileId={}", fileId);
            return Mono.just(JsonData.buildError("无法获取文件下载URL"));
        }

        return aiService.processDocument(fileId, accountId, fileUrl, fileName, fileType)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 文档处理失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("文档处理失败: " + error.getMessage()));
                });
    }

    /**
     * 智能检索（向量检索）
     */
    @PostMapping("/search")
    @Operation(summary = "智能检索", description = "基于向量的智能文档检索")
    public Mono<JsonData> search(@RequestBody Map<String, Object> request) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            log.error("❌ 用户未登录，无法执行检索");
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        String query = (String) request.getOrDefault("query", "");
        Integer topK = (Integer) request.getOrDefault("top_k", 10);
        topK = (topK < 1 || topK > 100) ? 10 : topK;

        log.info("🔍 向量检索: {} (用户: {})", query, accountId);

        return aiService.search(query, accountId, topK)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 检索失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("检索失败: " + error.getMessage()));
                });
    }

    /**
     * 混合检索（向量 + BM25关键词）
     */
    @PostMapping("/search/hybrid")
    @Operation(summary = "混合检索", description = "结合向量检索和BM25关键词检索，提升准确率")
    public Mono<JsonData> hybridSearch(@RequestBody Map<String, Object> request) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            log.error("❌ 用户未登录，无法执行混合检索");
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        String query = (String) request.getOrDefault("query", "");
        Integer topK = (Integer) request.getOrDefault("top_k", 10);
        topK = (topK < 1 || topK > 100) ? 10 : topK;
        
        String fusionMethod = (String) request.getOrDefault("fusion_method", "rrf");
        Double alpha = request.get("alpha") != null ?
            ((Number) request.get("alpha")).doubleValue() : 0.5;

        log.info("🔍 混合检索: {} (用户: {}, 方法: {}, alpha: {})",
                 query, accountId, fusionMethod, alpha);

        return aiService.hybridSearch(query, accountId, topK, fusionMethod, alpha)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 混合检索失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("混合检索失败: " + error.getMessage()));
                });
    }

    /**
     * 删除文件的向量数据
     */
    @DeleteMapping("/document/vectors/{fileId}")
    @Operation(summary = "删除文件向量", description = "删除文件的所有向量数据")
    public Mono<JsonData> deleteFileVectors(@PathVariable String fileId) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            log.error("❌ 用户未登录，无法删除向量: {}", fileId);
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        log.info("🗑️ 删除文件向量: {} (用户: {})", fileId, accountId);

        return aiService.deleteFileVectors(fileId)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 删除向量失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("删除失败: " + error.getMessage()));
                });
    }

    /**
     * 获取文件的向量信息
     */
    @GetMapping("/document/vectors/{fileId}")
    @Operation(summary = "获取文件向量信息", description = "查询文件的向量数据信息")
    public Mono<JsonData> getFileVectorInfo(@PathVariable String fileId) {
        return aiService.getFileVectorInfo(fileId)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 查询向量信息失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("查询失败: " + error.getMessage()));
                });
    }

    /**
     * AI服务健康检查
     */
    @GetMapping("/health")
    @Operation(summary = "AI服务健康检查", description = "检查AI服务是否正常运行")
    public Mono<JsonData> healthCheck() {
        return aiService.healthCheck()
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ AI服务不可用: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("AI服务不可用"));
                });
    }

    /**
     * 获取支持的文件格式
     */
    @GetMapping("/supported-formats")
    @Operation(summary = "支持的文件格式", description = "获取AI服务支持的文件格式列表")
    public Mono<JsonData> getSupportedFormats() {
        return aiService.getSupportedFormats()
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 查询支持格式失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("查询失败"));
                });
    }

    /**
     * 智能分类文件
     */
    @PostMapping("/classification/classify")
    @Operation(summary = "智能分类文件", description = "基于AI的文件智能分类和标签生成")
    public Mono<JsonData> classifyFile(@RequestBody Map<String, Object> request) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            log.error("❌ 用户未登录，无法分类文件");
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        String fileId = (String) request.getOrDefault("file_id", "");
        String fileName = (String) request.getOrDefault("file_name", "未知文件");
        String fileType = (String) request.getOrDefault("file_type", "");
        Boolean autoTag = (Boolean) request.getOrDefault("auto_tag", true);

        log.info("🏷️ 开始智能分类: {} (用户: {}, 文件ID: {})", fileName, accountId, fileId);

        // 生成文件下载URL
        String fileUrl = getFileDownloadUrl(fileId, accountId);
        if (fileUrl == null) {
            log.error("❌ 无法获取文件下载URL: fileId={}", fileId);
            return Mono.just(JsonData.buildError("无法获取文件下载URL"));
        }

        return aiService.classifyFile(fileId, accountId, fileUrl, fileName, fileType, autoTag)
                .flatMap(result -> {
                    log.info("📦 收到AI分类结果: {}", result);

                    // Python直接返回数据: {"file_id": "...", "category": "...", "sub_category": "...", "tags": [...], ...}
                    String category = (String) result.get("category");
                    String subCategory = (String) result.get("sub_category");
                    @SuppressWarnings("unchecked")
                    List<String> tagsList = (List<String>) result.get("tags");
                    String tags = tagsList != null ? String.join(",", tagsList) : "";
                    Double confidence = result.get("confidence") != null ?
                            ((Number) result.get("confidence")).doubleValue() : null;
                    String summary = (String) result.get("summary");

                    log.info("🔍 解析分类数据: category={}, subCategory={}, tags={}", category, subCategory, tags);

                    if (category == null || category.trim().isEmpty()) {
                        log.error("❌ 分类结果为空");
                        return Mono.just(JsonData.buildError("分类结果为空"));
                    }

                    // 保存分类结果到数据库
                    return aiClassificationService.saveClassificationResult(
                            Long.parseLong(fileId), accountId, category, subCategory,
                            tags, confidence, summary
                    ).map(saved -> {
                        if (saved) {
                            log.info("✅ AI分类结果已保存到数据库: 文件ID={}, 分类={}/{}", fileId, category, subCategory);
                        } else {
                            log.error("❌ AI分类结果保存失败");
                        }
                        return JsonData.buildSuccess(result);
                    });
                })
                .onErrorResume(error -> {
                    log.error("❌ 文件分类失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("分类失败: " + error.getMessage()));
                });
    }

    /**
     * 生成文件标签
     */
    @PostMapping("/classification/tags/generate")
    @Operation(summary = "生成文件标签", description = "根据文件内容生成智能标签")
    public Mono<JsonData> generateTags(@RequestBody Map<String, Object> request) {
        String content = (String) request.getOrDefault("content", "");
        String fileName = (String) request.getOrDefault("file_name", "未知文件");
        String fileType = (String) request.getOrDefault("file_type", "");
        Integer maxTags = (Integer) request.getOrDefault("max_tags", 5);
        maxTags = (maxTags < 1 || maxTags > 20) ? 5 : maxTags;

        log.info("🏷️ 生成标签: {}", fileName);

        return aiService.generateTags(content, fileName, fileType, maxTags)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 标签生成失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("标签生成失败: " + error.getMessage()));
                });
    }

    /**
     * 批量分类文件
     */
    @PostMapping("/classification/batch")
    @Operation(summary = "批量分类文件", description = "批量处理多个文件的智能分类")
    public Mono<JsonData> batchClassify(@RequestBody Map<String, Object> request) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            log.error("❌ 用户未登录，无法批量分类");
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        log.info("📦 批量分类任务 (用户: {})", accountId);

        // 处理文件列表，为每个文件生成下载URL
        @SuppressWarnings("unchecked")
        List<Map<String, Object>> files =
            (List<Map<String, Object>>) request.get("files");
        
        if (files == null || files.isEmpty()) {
            return Mono.just(JsonData.buildError("文件列表为空"));
        }

        // 为每个文件生成下载URL
        for (Map<String, Object> file : files) {
            String fileId = (String) file.get("file_id");
            if (fileId != null) {
                String fileUrl = getFileDownloadUrl(fileId, accountId);
                if (fileUrl != null) {
                    file.put("file_url", fileUrl);
                } else {
                    log.warn("⚠️ 无法生成文件URL: {}", fileId);
                }
            }
        }

        return aiService.batchClassify(request)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 批量分类失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("批量分类失败: " + error.getMessage()));
                });
    }

    /**
     * 获取分类类别
     */
    @GetMapping("/classification/categories")
    @Operation(summary = "获取分类类别", description = "获取系统支持的所有分类类别")
    public Mono<JsonData> getCategories() {
        return aiService.getCategories()
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 查询分类类别失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("查询失败"));
                });
    }

    /**
     * 获取热门标签
     */
    @GetMapping("/classification/tags/popular")
    @Operation(summary = "获取热门标签", description = "获取使用频率最高的标签")
    public Mono<JsonData> getPopularTags(@RequestParam(defaultValue = "20") Integer limit) {
        limit = (limit < 1 || limit > 100) ? 20 : limit;

        return aiService.getPopularTags(limit)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 查询热门标签失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("查询失败"));
                });
    }

    /**
     * RAG问答
     */
    @PostMapping("/qa/ask")
    @Operation(summary = "RAG问答", description = "基于文档内容的智能问答")
    public Mono<JsonData> askQuestion(@RequestBody Map<String, Object> request) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            log.error("❌ 用户未登录，无法进行问答");
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        String question = (String) request.getOrDefault("question", "");
        
        if (question == null || question.trim().isEmpty()) {
            return Mono.just(JsonData.buildError("问题不能为空"));
        }

        log.info("💬 RAG问答: {} (用户: {})", question, accountId);

        request.put("account_id", accountId);

        return aiService.askQuestion(request)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 问答失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("问答失败: " + error.getMessage()));
                });
    }

    /**
     * RAG流式问答
     */
    @PostMapping("/qa/ask/stream")
    @Operation(summary = "RAG流式问答", description = "基于文档内容的智能问答（流式返回）")
    public Mono<ResponseEntity<Flux<String>>> askQuestionStream(
            @RequestBody Map<String, Object> request) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            log.error("❌ 用户未登录，无法进行流式问答");
            return Mono.just(ResponseEntity
                    .status(401)
                    .body(Flux.just("data: {\"type\":\"error\",\"content\":\"用户未登录\"}\n\n")));
        }

        String question = (String) request.getOrDefault("question", "");
        
        if (question == null || question.trim().isEmpty()) {
            return Mono.just(ResponseEntity
                    .status(400)
                    .body(Flux.just("data: {\"type\":\"error\",\"content\":\"问题不能为空\"}\n\n")));
        }

        log.info("💬 RAG流式问答: {} (用户: {})", question, accountId);

        request.put("account_id", accountId);

        return aiService.askQuestionStream(request)
                .map(flux -> ResponseEntity.ok()
                        .header("Content-Type", "text/event-stream")
                        .header("Cache-Control", "no-cache")
                        .header("Connection", "keep-alive")
                        .body(flux))
                .onErrorResume(error -> {
                    log.error("❌ 流式问答失败: {}", error.getMessage(), error);
                    return Mono.just(ResponseEntity
                            .status(500)
                            .body(Flux.just(
                                    "data: {\"type\":\"error\",\"content\":\"" + error.getMessage() + "\"}\n\n")));
                });
    }

    /**
     * 生成文档摘要
     */
    @PostMapping("/classification/summary/generate")
    @Operation(summary = "生成文档摘要", description = "基于AI的文档摘要生成")
    public Mono<JsonData> generateSummary(@RequestBody Map<String, Object> request) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            log.error("❌ 用户未登录，无法生成摘要");
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        String fileId = (String) request.getOrDefault("file_id", "");
        String fileName = (String) request.getOrDefault("file_name", "未知文件");
        String fileType = (String) request.getOrDefault("file_type", "");
        Integer maxLength = (Integer) request.getOrDefault("max_length", 200);
        maxLength = (maxLength < 50 || maxLength > 500) ? 200 : maxLength;

        log.info("📝 生成摘要请求: fileId={}, fileName={}, fileType={}, accountId={}",
                 fileId, fileName, fileType, accountId);

        if (fileId == null || fileId.trim().isEmpty()) {
            log.error("❌ 文件ID为空");
            return Mono.just(JsonData.buildError("文件ID不能为空"));
        }

        // 生成文件下载URL
        String fileUrl = getFileDownloadUrl(fileId, accountId);
        if (fileUrl == null) {
            log.error("❌ 无法获取文件下载URL: fileId={}", fileId);
            return Mono.just(JsonData.buildError("无法获取文件下载URL，请确认文件存在"));
        }

        // 更新请求参数
        request.put("file_url", fileUrl);
        request.put("account_id", accountId);
        request.put("max_length", maxLength);

        log.info("✅ 开始生成摘要: fileUrl={}", fileUrl);

        return aiService.generateSummary(request)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 摘要生成失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("摘要生成失败: " + error.getMessage()));
                });
    }

    /**
     * 多模态检索
     */
    @PostMapping("/multimodal/search")
    @Operation(summary = "多模态检索", description = "跨图片、视频、音频、文档的智能检索")
    public Mono<JsonData> multimodalSearch(@RequestBody Map<String, Object> request) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            log.error("❌ 用户未登录，无法执行多模态检索");
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        String query = (String) request.getOrDefault("query", "");
        Integer topK = (Integer) request.getOrDefault("top_k", 10);
        topK = (topK < 1 || topK > 100) ? 10 : topK;
        
        @SuppressWarnings("unchecked")
        List<String> modalities = (List<String>) request.get("modalities");

        log.info("🔍 多模态检索: {} (用户: {}, 模态: {})", query, accountId, modalities);

        return aiService.multimodalSearch(query, accountId, modalities, topK)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 多模态检索失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("多模态检索失败: " + error.getMessage()));
                });
    }

    /**
     * 处理图片文件（简化版）
     */
    @PostMapping("/multimodal/process/image")
    @Operation(summary = "处理图片", description = "提取图片特征、描述和标签")
    public Mono<JsonData> processImage(@RequestBody Map<String, Object> request) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            log.error("❌ 用户未登录，无法处理图片");
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        String fileId = (String) request.getOrDefault("file_id", "");
        String fileName = (String) request.getOrDefault("file_name", "未知图片");

        log.info("🖼️ 开始处理图片: {} (用户: {}, 文件ID: {})", fileName, accountId, fileId);

        // 生成文件下载URL
        String fileUrl = getFileDownloadUrl(fileId, accountId);
        if (fileUrl == null) {
            log.error("❌ 无法获取文件下载URL: fileId={}", fileId);
            return Mono.just(JsonData.buildError("无法获取文件下载URL"));
        }

        return aiService.processImage(fileId, accountId, fileUrl, fileName)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 图片处理失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("图片处理失败: " + error.getMessage()));
                });
    }

    /**
     * 图片OCR + Vision AI完整处理
     */
    @PostMapping("/multimodal/process/image-ocr")
    @Operation(summary = "图片OCR+Vision处理", description = "OCR文字识别 + AI图片理解 + 可搜索")
    public Mono<JsonData> processImageOCR(@RequestBody Map<String, Object> request) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            log.error("❌ 用户未登录，无法处理图片");
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        String fileId = (String) request.getOrDefault("file_id", "");
        String fileName = (String) request.getOrDefault("file_name", "未知图片");

        log.info("🖼️ 开始OCR+Vision处理: {} (用户: {}, 文件ID: {})", fileName, accountId, fileId);

        // 生成文件下载URL
        String fileUrl = getFileDownloadUrl(fileId, accountId);
        if (fileUrl == null) {
            log.error("❌ 无法获取文件下载URL: fileId={}", fileId);
            return Mono.just(JsonData.buildError("无法获取文件下载URL"));
        }

        // 调用Python AI服务的OCR+Vision处理
        return aiService.processImageOCR(fileId, accountId, fileUrl, fileName)
                .flatMap(result -> {
                    try {
                        log.info("📦 收到图片处理结果: {}", result);

                        // 安全提取标签和描述信息
                        @SuppressWarnings("unchecked")
                        List<String> tagsList = result.get("tags") != null ?
                            (List<String>) result.get("tags") : null;
                        String tags = (tagsList != null && !tagsList.isEmpty()) ?
                            String.join(",", tagsList) : "";
                        
                        String ocrText = result.get("ocr_text") != null ?
                            (String) result.get("ocr_text") : "";
                        String visionDesc = result.get("vision_description") != null ?
                            (String) result.get("vision_description") : "";
                        
                        // 图片默认分类为"生活娱乐/图片"
                        String category = "生活娱乐";
                        String subCategory = "图片";
                        
                        log.info("🔍 解析图片数据: tags={}, ocr长度={}, 描述长度={}",
                                 tags, ocrText.length(), visionDesc.length());

                        // 保存分类结果到数据库
                        return aiClassificationService.saveClassificationResult(
                                Long.parseLong(fileId), accountId, category, subCategory,
                                tags, 0.9, visionDesc
                        ).map(saved -> {
                            if (saved) {
                                log.info("✅ 图片处理结果已保存到数据库: 文件ID={}, 标签={}", fileId, tags);
                            } else {
                                log.warn("⚠️ 图片处理结果保存失败");
                            }
                            return JsonData.buildSuccess(result);
                        });
                    } catch (Exception e) {
                        log.error("❌ 处理图片结果时出错: {}", e.getMessage(), e);
                        // 即使保存失败，也返回原始结果
                        return Mono.just(JsonData.buildSuccess(result));
                    }
                })
                .onErrorResume(error -> {
                    log.error("❌ 图片OCR处理失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("图片OCR处理失败: " + error.getMessage()));
                });
    }

    /**
     * 处理视频文件
     */
    @PostMapping("/multimodal/process/video")
    @Operation(summary = "处理视频", description = "提取视频关键帧、字幕和描述")
    public Mono<JsonData> processVideo(@RequestBody Map<String, Object> request) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            log.error("❌ 用户未登录，无法处理视频");
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        String fileId = (String) request.getOrDefault("file_id", "");
        String fileName = (String) request.getOrDefault("file_name", "未知视频");

        log.info("🎬 开始处理视频: {} (用户: {}, 文件ID: {})", fileName, accountId, fileId);

        // 生成文件下载URL
        String fileUrl = getFileDownloadUrl(fileId, accountId);
        if (fileUrl == null) {
            log.error("❌ 无法获取文件下载URL: fileId={}", fileId);
            return Mono.just(JsonData.buildError("无法获取文件下载URL"));
        }

        return aiService.processVideo(fileId, accountId, fileUrl, fileName)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 视频处理失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("视频处理失败: " + error.getMessage()));
                });
    }

    /**
     * 处理音频文件
     */
    @PostMapping("/multimodal/process/audio")
    @Operation(summary = "处理音频", description = "提取音频转录和描述")
    public Mono<JsonData> processAudio(@RequestBody Map<String, Object> request) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            log.error("❌ 用户未登录，无法处理音频");
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        String fileId = (String) request.getOrDefault("file_id", "");
        String fileName = (String) request.getOrDefault("file_name", "未知音频");

        log.info("🎵 开始处理音频: {} (用户: {}, 文件ID: {})", fileName, accountId, fileId);

        // 生成文件下载URL
        String fileUrl = getFileDownloadUrl(fileId, accountId);
        if (fileUrl == null) {
            log.error("❌ 无法获取文件下载URL: fileId={}", fileId);
            return Mono.just(JsonData.buildError("无法获取文件下载URL"));
        }

        return aiService.processAudio(fileId, accountId, fileUrl, fileName)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 音频处理失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("音频处理失败: " + error.getMessage()));
                });
    }

    /**
     * 获取支持的多模态类型
     */
    @GetMapping("/multimodal/supported-types")
    @Operation(summary = "支持的多模态类型", description = "获取系统支持的多模态文件类型")
    public Mono<JsonData> getSupportedModalities() {
        return aiService.getSupportedModalities()
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 查询支持类型失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("查询失败"));
                });
    }
}