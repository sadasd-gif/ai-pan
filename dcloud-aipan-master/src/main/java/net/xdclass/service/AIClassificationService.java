package net.xdclass.service;

import reactor.core.publisher.Mono;
import java.util.Map;

/**
 * AI分类服务接口
 */
public interface AIClassificationService {
    
    /**
     * 保存文件的AI分类结果
     * 
     * @param fileId 文件ID
     * @param accountId 用户ID
     * @param category 主分类
     * @param subCategory 子分类
     * @param tags 标签列表
     * @param confidence 置信度
     * @param summary 摘要
     * @return 保存结果
     */
    Mono<Boolean> saveClassificationResult(
        Long fileId, 
        Long accountId,
        String category,
        String subCategory,
        String tags,
        Double confidence,
        String summary
    );
    
    /**
     * 获取文件的AI分类信息
     * 
     * @param fileId 文件ID
     * @param accountId 用户ID
     * @return 分类信息
     */
    Mono<Map<String, Object>> getClassificationInfo(Long fileId, Long accountId);
}