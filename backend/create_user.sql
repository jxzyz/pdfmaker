-- 创建测试用户并设置余额的 SQL 脚本
-- 使用方法：psql -U postgres -d pdfmaker_db -f create_user.sql

-- 1. 创建用户（需要密码哈希，这里使用 Django 的密码格式）
-- 密码 'zhangyouzhe' 的 Django 哈希格式
-- 注意：实际使用时需要通过 Django 创建用户，这里仅设置余额

-- 2. 查找或创建用户记录
-- 由于用户表需要密码哈希，建议通过 Django 管理命令创建
-- 这个脚本仅用于演示如何通过 SQL 更新余额

-- 假设用户已经创建，更新余额
-- 将 username 替换为实际的用户名
UPDATE wallets 
SET balance = 10000.00,
    total_recharged = 10000.00
WHERE user_id = (
    SELECT id FROM users WHERE username = 'jxzyz'
);

-- 查看结果
SELECT u.username, u.email, w.balance, w.total_recharged 
FROM users u 
JOIN wallets w ON u.id = w.user_id 
WHERE u.username = 'jxzyz';
