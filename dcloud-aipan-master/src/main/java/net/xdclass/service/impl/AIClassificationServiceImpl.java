package net.xdclass.service.impl;

import com.baomidou.mybatisplus.core.conditions.update.UpdateWrapper;
import lombok.extern.slf4j.Slf4j;
import net.xdclass.mapper.AccountFileMapper;
import net.xdclass.model.AccountFileDO;
import net.xdclass.service.AIClassificationService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import reactor.core.publisher.Mono;

import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.Map;

/**
 * AI分类服务实现
 */
@Slf4j
@Service
public class AIClassificationServiceImpl implements AIClassificationService {
    
    @Autowired
    private AccountFileMapper accountFileMapper;
    
    @Override
    public Mono<Boolean> saveClassificationResult(
            Long fileId, 
            Long accountId,
            String category,
            String subCategory,
            String tags,
            Double confidence,
            String summary) {
        
        return Mono.fromCallable(() -> {
            try {
                UpdateWrapper<AccountFileDO> updateWrapper = new UpdateWrapper<>();
                updateWrapper.eq("id", fileId)
                            .eq("account_id", accountId);
                
                AccountFileDO accountFileDO = new AccountFileDO();
                accountFileDO.setAiCategory(category);
                accountFileDO.setAiSubCategory(subCategory);
                accountFileDO.setAiTags(tags);
                accountFileDO.setAiConfidence(confidence);
                if (summary != null && !summary.isEmpty()) {
                    accountFileDO.setAiSummary(summary);
                }
                accountFileDO.setAiProcessedTime(LocalDateTime.now());
                
                int result = accountFileMapper.update(accountFileDO, updateWrapper);
                
                if (result > 0) {
                    log.info("✅ AI分类结果已保存: fileId={}, category={}/{}", 
                            fileId, category, subCategory);
                    return true;
                } else {
                    log.warn("⚠️ AI分类结果保存失败: fileId={}", fileId);
                    return false;
                }
            } catch (Exception e) {
                log.error("❌ 保存AI分类结果异常: {}", e.getMessage(), e);
                return false;
            }
        });
    }
    
    @Override
    public Mono<Map<String, Object>> getClassificationInfo(Long fileId, Long accountId) {
        return Mono.fromCallable(() -> {
            try {
                AccountFileDO accountFileDO = accountFileMapper.selectById(fileId);
                
                Map<String, Object> result = new HashMap<>();
                if (accountFileDO != null) {
                    result.put("category", accountFileDO.getAiCategory());
                    result.put("sub_category", accountFileDO.getAiSubCategory());
                    result.put("tags", accountFileDO.getAiTags());
                    result.put("summary", accountFileDO.getAiSummary());
                    result.put("confidence", accountFileDO.getAiConfidence());
                    result.put("processed_time", accountFileDO.getAiProcessedTime());
                }
                
                return result;
            } catch (Exception e) {
                log.error("❌ 获取AI分类信息异常: {}", e.getMessage(), e);
                return new HashMap<>();
            }
        });
    }
}