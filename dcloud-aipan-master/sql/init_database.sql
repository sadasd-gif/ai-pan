-- =============================================
-- DCloud AIPan 数据库初始化脚本
-- =============================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS dcloud_aipan DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE dcloud_aipan;

-- 1. 用户表
CREATE TABLE IF NOT EXISTS `account` (
  `id` BIGINT NOT NULL PRIMARY KEY COMMENT 'ID',
  `username` VARCHAR(128) DEFAULT NULL COMMENT '用户名',
  `password` VARCHAR(256) DEFAULT NULL COMMENT '密码',
  `avatar_url` VARCHAR(512) DEFAULT NULL COMMENT '用户头像',
  `phone` VARCHAR(32) DEFAULT NULL COMMENT '手机号',
  `role` VARCHAR(16) DEFAULT 'COMMON' COMMENT '用户角色 COMMON, ADMIN',
  `del` TINYINT(1) DEFAULT 0 COMMENT '逻辑删除（1删除 0未删除）',
  `gmt_create` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `gmt_modified` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX idx_username (`username`),
  INDEX idx_phone (`phone`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户信息表';

-- 2. 文件表（物理存储）
CREATE TABLE IF NOT EXISTS `file` (
  `id` BIGINT NOT NULL PRIMARY KEY COMMENT '文件id',
  `account_id` BIGINT DEFAULT NULL COMMENT '用户id，是哪个用户初次上传的',
  `file_name` VARCHAR(255) DEFAULT NULL COMMENT '文件名称',
  `file_suffix` VARCHAR(32) DEFAULT NULL COMMENT '文件的后缀拓展名',
  `file_size` BIGINT DEFAULT NULL COMMENT '文件大小，字节',
  `object_key` VARCHAR(512) DEFAULT NULL COMMENT '文件的key',
  `identifier` VARCHAR(64) DEFAULT NULL COMMENT '唯一标识，文件MD5',
  `del` TINYINT(1) DEFAULT 0 COMMENT '逻辑删除（0未删除，1已删除）',
  `gmt_modified` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `gmt_create` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  UNIQUE KEY uk_identifier (`identifier`),
  INDEX idx_account_id (`account_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文件物理存储表';

-- 3. 用户文件关联表
CREATE TABLE IF NOT EXISTS `account_file` (
  `id` BIGINT NOT NULL PRIMARY KEY COMMENT 'id',
  `account_id` BIGINT DEFAULT NULL COMMENT '用户ID',
  `is_dir` INT DEFAULT 0 COMMENT '状态 0不是文件夹，1是文件夹',
  `parent_id` BIGINT DEFAULT 0 COMMENT '上层文件夹ID,顶层文件夹为0',
  `file_id` BIGINT DEFAULT NULL COMMENT '文件ID，真正存储的文件',
  `file_name` VARCHAR(255) DEFAULT NULL COMMENT '文件名称',
  `file_type` VARCHAR(32) DEFAULT NULL COMMENT '文件类型',
  `file_suffix` VARCHAR(32) DEFAULT NULL COMMENT '文件的后缀拓展名',
  `file_size` BIGINT DEFAULT NULL COMMENT '文件大小，字节',
  `del` TINYINT(1) DEFAULT 0 COMMENT '逻辑删除（0未删除，1已删除）',
  `del_time` DATETIME DEFAULT NULL COMMENT '删除日期',
  `gmt_modified` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `gmt_create` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  INDEX idx_account_id (`account_id`),
  INDEX idx_parent_id (`parent_id`),
  INDEX idx_file_id (`file_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户文件关联表';

-- 4. 文件分片信息表
CREATE TABLE IF NOT EXISTS `file_chunk` (
  `id` BIGINT NOT NULL PRIMARY KEY COMMENT 'ID',
  `identifier` VARCHAR(64) DEFAULT NULL COMMENT '文件唯一标识（md5）',
  `upload_id` VARCHAR(128) DEFAULT NULL COMMENT '分片上传ID',
  `file_name` VARCHAR(255) DEFAULT NULL COMMENT '文件名',
  `bucket_name` VARCHAR(64) DEFAULT NULL COMMENT '所属桶名',
  `object_key` VARCHAR(512) DEFAULT NULL COMMENT '文件的key',
  `total_size` BIGINT DEFAULT NULL COMMENT '总文件大小（byte）',
  `chunk_size` BIGINT DEFAULT NULL COMMENT '每个分片大小（byte）',
  `chunk_num` INT DEFAULT NULL COMMENT '分片数量',
  `account_id` BIGINT DEFAULT NULL COMMENT '用户ID',
  `gmt_create` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `gmt_modified` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  UNIQUE KEY uk_identifier_account (`identifier`, `account_id`),
  INDEX idx_account_id (`account_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文件分片信息表';

-- 5. 分享表
CREATE TABLE IF NOT EXISTS `share` (
  `id` BIGINT NOT NULL PRIMARY KEY COMMENT '分享id',
  `share_name` VARCHAR(255) DEFAULT NULL COMMENT '分享名称',
  `share_type` VARCHAR(16) DEFAULT NULL COMMENT '分享类型（no_code没有提取码 ,need_code有提取码）',
  `share_day_type` INT DEFAULT NULL COMMENT '分享类型（0 永久有效；1: 7天有效；2: 30天有效）',
  `share_day` INT DEFAULT NULL COMMENT '分享有效天数（永久有效为0）',
  `share_end_time` DATETIME DEFAULT NULL COMMENT '分享结束时间',
  `share_url` VARCHAR(255) DEFAULT NULL COMMENT '分享链接地址',
  `share_code` VARCHAR(16) DEFAULT NULL COMMENT '分享提取码',
  `share_status` VARCHAR(16) DEFAULT 'used' COMMENT '分享状态  used正常, expired已失效,  cancled取消',
  `account_id` BIGINT DEFAULT NULL COMMENT '分享创建人',
  `gmt_create` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `gmt_modified` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX idx_account_id (`account_id`),
  INDEX idx_share_status (`share_status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户分享表';

-- 6. 分享文件关联表
CREATE TABLE IF NOT EXISTS `share_file` (
  `id` BIGINT NOT NULL PRIMARY KEY COMMENT '主键ID',
  `share_id` BIGINT DEFAULT NULL COMMENT '分享id',
  `account_file_id` BIGINT DEFAULT NULL COMMENT '用户文件的ID',
  `account_id` BIGINT DEFAULT NULL COMMENT '创建者id',
  `gmt_create` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '分享时间',
  `gmt_modified` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  INDEX idx_share_id (`share_id`),
  INDEX idx_account_file_id (`account_file_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文件分享表';

-- 7. 存储信息表
CREATE TABLE IF NOT EXISTS `storage` (
  `id` BIGINT NOT NULL PRIMARY KEY COMMENT 'ID',
  `account_id` BIGINT DEFAULT NULL COMMENT '所属用户',
  `used_size` BIGINT DEFAULT 0 COMMENT '占用存储大小',
  `total_size` BIGINT DEFAULT 10737418240 COMMENT '总容量大小，字节存储（默认10GB）',
  `gmt_create` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `gmt_modified` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  UNIQUE KEY uk_account_id (`account_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='存储信息表';

-- 8. 文件类型表
CREATE TABLE IF NOT EXISTS `file_type` (
  `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY COMMENT 'ID',
  `file_type` VARCHAR(32) DEFAULT NULL COMMENT '文件类型',
  `file_type_desc` VARCHAR(64) DEFAULT NULL COMMENT '文件类型描述'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文件类型表';

-- 9. 文件后缀表
CREATE TABLE IF NOT EXISTS `file_suffix` (
  `id` INT NOT NULL AUTO_INCREMENT PRIMARY KEY COMMENT 'ID',
  `file_suffix` VARCHAR(32) DEFAULT NULL COMMENT '文件扩展名',
  `file_type_id` INT DEFAULT NULL COMMENT '文件类型ID',
  INDEX idx_file_type_id (`file_type_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='文件后缀分类表';

-- =============================================
-- 初始化基础数据
-- =============================================

-- 插入文件类型
INSERT INTO `file_type` (`file_type`, `file_type_desc`) VALUES
('common', '普通文件'),
('compress', '压缩文件'),
('excel', 'Excel文件'),
('word', 'Word文档'),
('pdf', 'PDF文档'),
('txt', '文本文件'),
('img', '图片'),
('audio', '音频'),
('video', '视频'),
('ppt', 'PPT演示文稿'),
('code', '源码文件'),
('csv', 'CSV文件'),
('md', 'Markdown文档');

-- 插入文件后缀映射
INSERT INTO `file_suffix` (`file_suffix`, `file_type_id`) VALUES
-- 压缩文件
('zip', 2), ('rar', 2), ('7z', 2), ('tar', 2), ('gz', 2),
-- Excel
('xlsx', 3), ('xls', 3), ('xlsm', 3),
-- Word
('docx', 4), ('doc', 4),
-- PDF
('pdf', 5),
-- 文本
('txt', 6),
-- 图片
('jpg', 7), ('jpeg', 7), ('png', 7), ('gif', 7), ('bmp', 7), ('webp', 7), ('svg', 7), ('ico', 7),
-- 音频
('mp3', 8), ('wav', 8), ('flac', 8), ('aac', 8), ('m4a', 8), ('wma', 8),
-- 视频
('mp4', 9), ('avi', 9), ('mkv', 9), ('mov', 9), ('wmv', 9), ('flv', 9), ('webm', 9),
-- PPT
('pptx', 10), ('ppt', 10),
-- 代码
('java', 11), ('py', 11), ('js', 11), ('html', 11), ('css', 11), ('cpp', 11), ('c', 11), ('go', 11), ('rs', 11), ('ts', 11), ('vue', 11), ('json', 11), ('xml', 11), ('yaml', 11), ('yml', 11),
-- CSV
('csv', 12),
-- Markdown
('md', 13);

-- 插入测试管理员账户（密码: admin123，实际使用时需要加密）
INSERT INTO `account` (`id`, `username`, `password`, `role`, `gmt_create`, `gmt_modified`) 
VALUES (1, 'admin', '$2a$10$N.zmdr9k7uOCQb376NoUnuTJ8iAt6Z5EHsM8lE9lBOsl7iAt6Z5EH', 'ADMIN', NOW(), NOW());

-- 为管理员创建存储空间（10GB）
INSERT INTO `storage` (`id`, `account_id`, `used_size`, `total_size`, `gmt_create`, `gmt_modified`)
VALUES (1, 1, 0, 10737418240, NOW(), NOW());

-- =============================================
-- 完成
-- =============================================
SELECT 'Database initialization completed successfully!' AS message;