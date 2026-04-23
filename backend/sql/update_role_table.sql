-- 更新 role 表结构，添加 remark 字段并修正 role_type 类型
-- 执行: mysql -u root -p feifanxgd < sql/update_role_table.sql

-- 添加 remark 字段（如果不存在）
ALTER TABLE `role` ADD COLUMN IF NOT EXISTS `remark` VARCHAR(500) DEFAULT NULL AFTER `permissions`;

-- 修改 role_type 从 INT 改为 VARCHAR(20)
ALTER TABLE `role` MODIFY COLUMN `role_type` VARCHAR(20) DEFAULT 'custom';
