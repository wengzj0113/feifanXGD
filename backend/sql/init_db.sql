-- 飞凡MES系统数据库初始化脚本
-- 执行方式: mysql -u root -p feifanxgd < sql/init_db.sql
-- 注意：表结构应先通过 create_tables.sql 创建

USE feifanxgd;

-- 检查表是否存在
SELECT COUNT(*) AS table_count FROM information_schema.tables WHERE table_schema = 'feifanxgd';

-- 如果需要插入默认管理员（密码需通过 init_db.py 生成）
-- 此文件仅作为参考，实际初始化请使用 init_db.py

SELECT 'Please use init_db.py for user initialization (generates random password).' AS status;
