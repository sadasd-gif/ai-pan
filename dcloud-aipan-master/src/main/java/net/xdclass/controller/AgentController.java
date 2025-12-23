package net.xdclass.controller;

import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.extern.slf4j.Slf4j;
import net.xdclass.dto.AccountDTO;
import net.xdclass.interceptor.LoginInterceptor;
import net.xdclass.service.AIService;
import net.xdclass.util.JsonData;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Agent智能体控制器
 * 提供Agent对话、任务执行、会话管理等功能
 */
@Slf4j
@RestController
@RequestMapping("/api/agent/v1")
@Tag(name = "Agent智能体", description = "基于LangChain的智能助手，支持多轮对话和工具调用")
public class AgentController {

    @Autowired
    private AIService aiService;

    /**
     * 获取当前登录用户ID
     */
    private Long getCurrentAccountId() {
        AccountDTO accountDTO = LoginInterceptor.threadLocal.get();
        if (accountDTO == null) {
            log.error("❌ ThreadLocal中没有用户信息，可能拦截器未生效");
            return null;
        }
        log.debug("✅ 获取用户信息: ID={}, Username={}", accountDTO.getId(), accountDTO.getUsername());
        return accountDTO.getId();
    }

    /**
     * Agent对话
     */
    @PostMapping("/chat")
    @Operation(summary = "Agent对话", description = "与智能助手进行多轮对话，自动调用工具完成任务")
    public Mono<JsonData> chat(@RequestBody Map<String, Object> request) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            log.error("❌ 用户未登录，无法使用Agent");
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        String message = (String) request.getOrDefault("message", "");
        String sessionId = (String) request.getOrDefault("session_id", "default");
        Boolean stream = (Boolean) request.getOrDefault("stream", false);

        if (message == null || message.trim().isEmpty()) {
            return Mono.just(JsonData.buildError("消息不能为空"));
        }

        log.info("💬 Agent对话: 用户={}, 会话={}, 消息={}", accountId, sessionId, message);

        // 构建请求
        Map<String, Object> agentRequest = new HashMap<>();
        agentRequest.put("message", message);
        agentRequest.put("session_id", sessionId);
        agentRequest.put("account_id", accountId);
        agentRequest.put("stream", stream);

        return aiService.agentChat(agentRequest)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ Agent对话失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("对话失败: " + error.getMessage()));
                });
    }

    /**
     * Agent流式对话
     */
    @PostMapping("/chat/stream")
    @Operation(summary = "Agent流式对话", description = "流式返回Agent响应")
    public Mono<ResponseEntity<Flux<String>>> chatStream(@RequestBody Map<String, Object> request) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            log.error("❌ 用户未登录，无法使用Agent");
            return Mono.just(ResponseEntity
                    .status(401)
                    .body(Flux.just("data: {\"type\":\"error\",\"content\":\"用户未登录\"}\n\n")));
        }

        String message = (String) request.getOrDefault("message", "");
        String sessionId = (String) request.getOrDefault("session_id", "default");

        if (message == null || message.trim().isEmpty()) {
            return Mono.just(ResponseEntity
                    .status(400)
                    .body(Flux.just("data: {\"type\":\"error\",\"content\":\"消息不能为空\"}\n\n")));
        }

        log.info("💬 Agent流式对话: 用户={}, 会话={}", accountId, sessionId);

        // 构建请求
        Map<String, Object> agentRequest = new HashMap<>();
        agentRequest.put("message", message);
        agentRequest.put("session_id", sessionId);
        agentRequest.put("account_id", accountId);

        return aiService.agentChatStream(agentRequest)
                .map(flux -> ResponseEntity.ok()
                        .header("Content-Type", "text/event-stream")
                        .header("Cache-Control", "no-cache")
                        .header("Connection", "keep-alive")
                        .body(flux))
                .onErrorResume(error -> {
                    log.error("❌ 流式对话失败: {}", error.getMessage(), error);
                    return Mono.just(ResponseEntity
                            .status(500)
                            .body(Flux.just(
                                    "data: {\"type\":\"error\",\"content\":\"" + error.getMessage() + "\"}\n\n")));
                });
    }

    /**
     * 执行单个任务
     */
    @PostMapping("/task/execute")
    @Operation(summary = "执行任务", description = "执行单个任务，无需会话上下文")
    public Mono<JsonData> executeTask(@RequestBody Map<String, Object> request) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            log.error("❌ 用户未登录，无法执行任务");
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        String task = (String) request.getOrDefault("task", "");

        if (task == null || task.trim().isEmpty()) {
            return Mono.just(JsonData.buildError("任务描述不能为空"));
        }

        log.info("🎯 执行任务: {}", task);

        request.put("account_id", accountId);

        return aiService.agentExecuteTask(request)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 任务执行失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("任务执行失败: " + error.getMessage()));
                });
    }

    /**
     * 批量执行任务
     */
    @PostMapping("/task/batch")
    @Operation(summary = "批量执行任务", description = "按顺序执行多个任务")
    public Mono<JsonData> batchExecute(@RequestBody Map<String, Object> request) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            log.error("❌ 用户未登录，无法批量执行");
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        @SuppressWarnings("unchecked")
        List<String> tasks = (List<String>) request.get("tasks");

        if (tasks == null || tasks.isEmpty()) {
            return Mono.just(JsonData.buildError("任务列表不能为空"));
        }

        log.info("📦 批量执行任务: {}个", tasks.size());

        request.put("account_id", accountId);

        return aiService.agentBatchExecute(request)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 批量执行失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("批量执行失败: " + error.getMessage()));
                });
    }

    /**
     * 获取会话历史
     */
    @GetMapping("/session/history")
    @Operation(summary = "获取会话历史", description = "获取指定会话的消息历史")
    public Mono<JsonData> getSessionHistory(
            @RequestParam String sessionId,
            @RequestParam(defaultValue = "20") Integer limit) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        return aiService.agentGetSessionHistory(accountId, sessionId, limit)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 获取历史失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("获取失败: " + error.getMessage()));
                });
    }

    /**
     * 清除会话
     */
    @DeleteMapping("/session/clear")
    @Operation(summary = "清除会话", description = "删除指定会话的所有消息")
    public Mono<JsonData> clearSession(@RequestParam String sessionId) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        return aiService.agentClearSession(accountId, sessionId)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 清除会话失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("清除失败: " + error.getMessage()));
                });
    }

    /**
     * 列出所有会话
     */
    @GetMapping("/session/list")
    @Operation(summary = "列出所有会话", description = "获取用户的所有会话列表")
    public Mono<JsonData> listSessions() {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        return aiService.agentListSessions(accountId)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 获取会话列表失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("获取失败: " + error.getMessage()));
                });
    }

    /**
     * 获取会话摘要
     */
    @GetMapping("/session/summary")
    @Operation(summary = "获取会话摘要", description = "获取会话的统计信息和摘要")
    public Mono<JsonData> getSessionSummary(@RequestParam String sessionId) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        return aiService.agentGetSessionSummary(accountId, sessionId)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 获取摘要失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("获取失败: " + error.getMessage()));
                });
    }

    /**
     * 获取可用工具列表
     */
    @GetMapping("/tools")
    @Operation(summary = "获取可用工具", description = "获取Agent可以使用的所有工具及其描述")
    public Mono<JsonData> getTools() {
        return aiService.agentGetTools()
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 获取工具列表失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("获取失败: " + error.getMessage()));
                });
    }

    /**
     * 保存到长期记忆
     */
    @PostMapping("/memory/save")
    @Operation(summary = "保存到长期记忆", description = "将重要信息保存到长期记忆")
    public Mono<JsonData> saveToLongTerm(@RequestBody Map<String, Object> request) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        request.put("account_id", accountId);

        return aiService.agentSaveMemory(request)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 保存记忆失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("保存失败: " + error.getMessage()));
                });
    }

    /**
     * 获取长期记忆
     */
    @GetMapping("/memory/long-term")
    @Operation(summary = "获取长期记忆", description = "获取用户的长期记忆列表")
    public Mono<JsonData> getLongTermMemory(@RequestParam(defaultValue = "5") Integer limit) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        return aiService.agentGetLongTermMemory(accountId, limit)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 获取长期记忆失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("获取失败: " + error.getMessage()));
                });
    }

    /**
     * 搜索记忆
     */
    @GetMapping("/memory/search")
    @Operation(summary = "搜索记忆", description = "在长期记忆中搜索相关内容")
    public Mono<JsonData> searchMemory(
            @RequestParam String query,
            @RequestParam(defaultValue = "3") Integer limit) {
        final Long accountId = getCurrentAccountId();

        if (accountId == null) {
            return Mono.just(JsonData.buildError("用户未登录，请先登录"));
        }

        return aiService.agentSearchMemory(accountId, query, limit)
                .map(JsonData::buildSuccess)
                .onErrorResume(error -> {
                    log.error("❌ 搜索记忆失败: {}", error.getMessage(), error);
                    return Mono.just(JsonData.buildError("搜索失败: " + error.getMessage()));
                });
    }
}