-- Agent智能体扩展表
-- 用于存储Agent会话、记忆等信息

-- 1. Agent会话表
CREATE TABLE IF NOT EXISTS `agent_session` (
    `id` BIGINT(20) NOT NULL AUTO_INCREMENT COMMENT '会话ID',
    `session_id` VARCHAR(64) NOT NULL COMMENT '会话唯一标识',
    `account_id` BIGINT(20) NOT NULL COMMENT '用户ID',
    `title` VARCHAR(255) DEFAULT NULL COMMENT '会话标题',
    `message_count` INT(11) DEFAULT 0 COMMENT '消息数量',
    `last_message` TEXT COMMENT '最后一条消息',
    `last_time` DATETIME DEFAULT NULL COMMENT '最后活动时间',
    `status` TINYINT(1) DEFAULT 1 COMMENT '状态: 1-活跃, 0-已归档',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_session_id` (`session_id`),
    KEY `idx_account_id` (`account_id`),
    KEY `idx_last_time` (`last_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='Agent会话表';

-- 2. Agent消息表
CREATE TABLE IF NOT EXISTS `agent_message` (
    `id` BIGINT(20) NOT NULL AUTO_INCREMENT COMMENT '消息ID',
    `session_id` VARCHAR(64) NOT NULL COMMENT '会话ID',
    `account_id` BIGINT(20) NOT NULL COMMENT '用户ID',
    `role` VARCHAR(20) NOT NULL COMMENT '角色: user/assistant/system',
    `content` TEXT NOT NULL COMMENT '消息内容',
    `metadata` JSON DEFAULT NULL COMMENT '元数据(工具调用等)',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (`id`),
    KEY `idx_session_id` (`session_id`),
    KEY `idx_account_id` (`account_id`),
    KEY `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='Agent消息表';

-- 3. Agent长期记忆表
CREATE TABLE IF NOT EXISTS `agent_memory` (
    `id` BIGINT(20) NOT NULL AUTO_INCREMENT COMMENT '记忆ID',
    `account_id` BIGINT(20) NOT NULL COMMENT '用户ID',
    `session_id` VARCHAR(64) DEFAULT NULL COMMENT '来源会话ID',
    `summary` TEXT NOT NULL COMMENT '记忆摘要',
    `key_points` JSON DEFAULT NULL COMMENT '关键要点',
    `importance` TINYINT(1) DEFAULT 5 COMMENT '重要性: 1-10',
    `access_count` INT(11) DEFAULT 0 COMMENT '访问次数',
    `last_access_time` DATETIME DEFAULT NULL COMMENT '最后访问时间',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (`id`),
    KEY `idx_account_id` (`account_id`),
    KEY `idx_importance` (`importance`),
    KEY `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='Agent长期记忆表';

-- 4. Agent工具使用记录表
CREATE TABLE IF NOT EXISTS `agent_tool_usage` (
    `id` BIGINT(20) NOT NULL AUTO_INCREMENT COMMENT '记录ID',
    `session_id` VARCHAR(64) NOT NULL COMMENT '会话ID',
    `account_id` BIGINT(20) NOT NULL COMMENT '用户ID',
    `tool_name` VARCHAR(100) NOT NULL COMMENT '工具名称',
    `tool_input` JSON DEFAULT NULL COMMENT '工具输入',
    `tool_output` TEXT COMMENT '工具输出(截断)',
    `success` TINYINT(1) DEFAULT 1 COMMENT '是否成功',
    `error_message` TEXT COMMENT '错误信息',
    `execution_time` INT(11) DEFAULT 0 COMMENT '执行时间(毫秒)',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    PRIMARY KEY (`id`),
    KEY `idx_session_id` (`session_id`),
    KEY `idx_account_id` (`account_id`),
    KEY `idx_tool_name` (`tool_name`),
    KEY `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='Agent工具使用记录表';

-- 5. Agent任务执行记录表
CREATE TABLE IF NOT EXISTS `agent_task` (
    `id` BIGINT(20) NOT NULL AUTO_INCREMENT COMMENT '任务ID',
    `task_id` VARCHAR(64) NOT NULL COMMENT '任务唯一标识',
    `account_id` BIGINT(20) NOT NULL COMMENT '用户ID',
    `task_description` TEXT NOT NULL COMMENT '任务描述',
    `task_type` VARCHAR(50) DEFAULT 'single' COMMENT '任务类型: single/batch',
    `status` VARCHAR(20) DEFAULT 'pending' COMMENT '状态: pending/running/completed/failed',
    `result` TEXT COMMENT '执行结果',
    `steps` INT(11) DEFAULT 0 COMMENT '执行步骤数',
    `tools_used` JSON DEFAULT NULL COMMENT '使用的工具列表',
    `start_time` DATETIME DEFAULT NULL COMMENT '开始时间',
    `end_time` DATETIME DEFAULT NULL COMMENT '结束时间',
    `execution_time` INT(11) DEFAULT 0 COMMENT '执行时间(秒)',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_task_id` (`task_id`),
    KEY `idx_account_id` (`account_id`),
    KEY `idx_status` (`status`),
    KEY `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='Agent任务执行记录表';

-- 插入示例数据
INSERT INTO `agent_session` (`session_id`, `account_id`, `title`, `message_count`, `last_message`, `last_time`, `status`) 
VALUES 
('demo_session_001', 1, '文件管理咨询', 5, '帮我找一下关于项目的文档', NOW(), 1);

-- 查询统计
-- 用户会话统计
SELECT 
    account_id,
    COUNT(*) as session_count,
    SUM(message_count) as total_messages,
    MAX(last_time) as last_active
FROM agent_session
WHERE status = 1
GROUP BY account_id;

-- 工具使用统计
SELECT 
    tool_name,
    COUNT(*) as usage_count,
    AVG(execution_time) as avg_time,
    SUM(CASE WHEN success = 1 THEN 1 ELSE 0 END) as success_count
FROM agent_tool_usage
GROUP BY tool_name
ORDER BY usage_count DESC;