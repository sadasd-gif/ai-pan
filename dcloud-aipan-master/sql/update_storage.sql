-- 更新存储空间使用情况的SQL脚本

-- 1. 检查storage表是否有数据
SELECT 
    s.id,
    s.account_id,
    s.used_size as current_used_size,
    s.total_size,
    a.username,
    a.phone
FROM storage s
LEFT JOIN account a ON s.account_id = a.id;

-- 2. 计算每个用户实际使用的存储空间
SELECT 
    af.account_id,
    SUM(CASE WHEN af.is_dir = 0 THEN af.file_size ELSE 0 END) as actual_used_size,
    COUNT(CASE WHEN af.is_dir = 0 THEN 1 END) as file_count
FROM account_file af
WHERE af.del = 0
GROUP BY af.account_id;

-- 3. 更新storage表，将实际使用空间同步到数据库
UPDATE storage s
INNER JOIN (
    SELECT 
        af.account_id,
        COALESCE(SUM(CASE WHEN af.is_dir = 0 THEN af.file_size ELSE 0 END), 0) as actual_used_size
    FROM account_file af
    WHERE af.del = 0
    GROUP BY af.account_id
) calc ON s.account_id = calc.account_id
SET s.used_size = calc.actual_used_size;

-- 4. 对于没有上传任何文件的用户，确保used_size为0
UPDATE storage s
LEFT JOIN (
    SELECT DISTINCT account_id 
    FROM account_file 
    WHERE del = 0 AND is_dir = 0
) af ON s.account_id = af.account_id
SET s.used_size = 0
WHERE af.account_id IS NULL;

-- 5. 再次查看更新后的结果
SELECT 
    s.id,
    s.account_id,
    s.used_size,
    s.total_size,
    ROUND(s.used_size / 1024 / 1024, 2) as used_mb,
    ROUND(s.total_size / 1024 / 1024 / 1024, 2) as total_gb,
    ROUND((s.used_size / s.total_size) * 100, 2) as usage_percent,
    a.username
FROM storage s
LEFT JOIN account a ON s.account_id = a.id;