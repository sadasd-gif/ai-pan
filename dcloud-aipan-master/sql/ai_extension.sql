-- AI功能数据库扩展脚本
-- 用于支持智能文档处理、向量检索、AI对话等功能

-- 1. 文档AI处理记录表
CREATE TABLE IF NOT EXISTS `file_ai_process` (
  `id` BIGINT(20) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `file_id` VARCHAR(64) NOT NULL COMMENT '文件ID',
  `account_id` BIGINT(20) NOT NULL COMMENT '用户ID',
  `process_type` VARCHAR(32) NOT NULL COMMENT '处理类型: embedding, ocr, summary, translate',
  `process_status` TINYINT(2) NOT NULL DEFAULT 0 COMMENT '处理状态: 0-待处理, 1-处理中, 2-成功, 3-失败',
  `result_data` TEXT COMMENT '处理结果JSON',
  `error_msg` VARCHAR(500) COMMENT '错误信息',
  `chunk_count` INT(11) DEFAULT 0 COMMENT '文本分块数量',
  `vector_indexed` TINYINT(1) DEFAULT 0 COMMENT '是否已建立向量索引',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `idx_file_id` (`file_id`),
  KEY `idx_account_id` (`account_id`),
  KEY `idx_process_type` (`process_type`),
  KEY `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文件AI处理记录表';

-- 2. AI对话会话表
CREATE TABLE IF NOT EXISTS `ai_chat_session` (
  `id` BIGINT(20) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `session_id` VARCHAR(64) NOT NULL COMMENT '会话ID',
  `account_id` BIGINT(20) NOT NULL COMMENT '用户ID',
  `session_name` VARCHAR(200) COMMENT '会话名称',
  `context_file_ids` TEXT COMMENT '关联的文件ID列表(JSON数组)',
  `message_count` INT(11) DEFAULT 0 COMMENT '消息数量',
  `last_message_time` DATETIME COMMENT '最后消息时间',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_session_id` (`session_id`),
  KEY `idx_account_id` (`account_id`),
  KEY `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='AI对话会话表';

-- 3. AI对话消息表
CREATE TABLE IF NOT EXISTS `ai_chat_message` (
  `id` BIGINT(20) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `session_id` VARCHAR(64) NOT NULL COMMENT '会话ID',
  `account_id` BIGINT(20) NOT NULL COMMENT '用户ID',
  `role` VARCHAR(20) NOT NULL COMMENT '角色: user, assistant, system',
  `content` TEXT NOT NULL COMMENT '消息内容',
  `tokens` INT(11) DEFAULT 0 COMMENT 'Token数量',
  `model` VARCHAR(50) COMMENT '使用的模型',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_session_id` (`session_id`),
  KEY `idx_account_id` (`account_id`),
  KEY `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='AI对话消息表';

-- 4. 文档摘要表
CREATE TABLE IF NOT EXISTS `file_summary` (
  `id` BIGINT(20) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `file_id` VARCHAR(64) NOT NULL COMMENT '文件ID',
  `account_id` BIGINT(20) NOT NULL COMMENT '用户ID',
  `summary_type` VARCHAR(32) NOT NULL COMMENT '摘要类型: brief, detailed, keywords',
  `summary_content` TEXT NOT NULL COMMENT '摘要内容',
  `language` VARCHAR(10) DEFAULT 'zh' COMMENT '语言',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `idx_file_id` (`file_id`),
  KEY `idx_account_id` (`account_id`),
  KEY `idx_summary_type` (`summary_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文档摘要表';

-- 5. 智能标签表
CREATE TABLE IF NOT EXISTS `file_ai_tag` (
  `id` BIGINT(20) NOT NULL AUTO_INCREMENT COMMENT '主键ID',
  `file_id` VARCHAR(64) NOT NULL COMMENT '文件ID',
  `account_id` BIGINT(20) NOT NULL COMMENT '用户ID',
  `tag_name` VARCHAR(50) NOT NULL COMMENT '标签名称',
  `tag_type` VARCHAR(20) NOT NULL COMMENT '标签类型: auto, manual',
  `confidence` DECIMAL(5,4) DEFAULT 0.0000 COMMENT '置信度(0-1)',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_file_id` (`file_id`),
  KEY `idx_account_id` (`account_id`),
  KEY `idx_tag_name` (`tag_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文件智能标签表';

-- 6. 扩展现有file表，添加AI相关字段
ALTER TABLE `file` 
ADD COLUMN `ai_processed` TINYINT(1) DEFAULT 0 COMMENT '是否已AI处理' AFTER `file_size`,
ADD COLUMN `has_summary` TINYINT(1) DEFAULT 0 COMMENT '是否有摘要' AFTER `ai_processed`,
ADD COLUMN `has_vector` TINYINT(1) DEFAULT 0 COMMENT '是否有向量索引' AFTER `has_summary`,
ADD COLUMN `ocr_text` LONGTEXT COMMENT 'OCR识别文本' AFTER `has_vector`;

-- 7. 扩展account表，添加AI使用统计
ALTER TABLE `account`
ADD COLUMN `ai_query_count` INT(11) DEFAULT 0 COMMENT 'AI查询次数' AFTER `total_size`,
ADD COLUMN `ai_quota_used` BIGINT(20) DEFAULT 0 COMMENT 'AI配额使用量(tokens)' AFTER `ai_query_count`,
ADD COLUMN `ai_quota_limit` BIGINT(20) DEFAULT 1000000 COMMENT 'AI配额限制(tokens)' AFTER `ai_quota_used`;

-- 8. 创建索引优化查询性能
CREATE INDEX idx_file_ai_processed ON `file`(`ai_processed`, `create_time`);
CREATE INDEX idx_file_has_vector ON `file`(`has_vector`, `account_id`);

-- 插入初始化数据
INSERT INTO `file_ai_process` (`file_id`, `account_id`, `process_type`, `process_status`, `create_time`) 
VALUES ('test_file_001', 1, 'embedding', 0, NOW())
ON DUPLICATE KEY UPDATE `update_time` = NOW();

-- 完成提示
SELECT '✅ AI功能数据库扩展完成！' AS message;
SELECT 'ℹ️ 新增表: file_ai_process, ai_chat_session, ai_chat_message, file_summary, file_ai_tag' AS info;
SELECT 'ℹ️ 扩展表: file, account' AS info;