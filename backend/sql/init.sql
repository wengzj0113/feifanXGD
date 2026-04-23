-- ============================================
-- FeifanXGD MES System Database Schema
-- Version: 2.0.0
-- Date: 2026-04-12
-- Aligned with SQLAlchemy Models
-- ============================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS feifanxgd DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE feifanxgd;

-- ============================================
-- 1. 基础表
-- ============================================

-- 角色表 (matches user.py Role model)
CREATE TABLE IF NOT EXISTS `role` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `role_name` VARCHAR(50) NOT NULL,
  `role_code` VARCHAR(50) NOT NULL,
  `role_type` INT DEFAULT 1,
  `permissions` VARCHAR(1000) DEFAULT NULL,
  `status` INT DEFAULT 1,
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_role_code` (`role_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 用户表 (matches user.py User model)
CREATE TABLE IF NOT EXISTS `user` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `username` VARCHAR(50) NOT NULL,
  `password_hash` VARCHAR(255) NOT NULL,
  `real_name` VARCHAR(50) NOT NULL,
  `phone` VARCHAR(11) NOT NULL,
  `email` VARCHAR(100) DEFAULT NULL,
  `role_id` INT UNSIGNED NOT NULL,
  `department` VARCHAR(50) DEFAULT NULL,
  `remark` VARCHAR(500) DEFAULT NULL,
  `force_password_change` TINYINT(1) DEFAULT 0,
  `status` INT DEFAULT 1,
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_username` (`username`),
  UNIQUE KEY `uk_phone` (`phone`),
  KEY `idx_role_id` (`role_id`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 数据字典类型表 (matches dict.py SysDictType model)
CREATE TABLE IF NOT EXISTS `sys_dict_type` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `dict_name` VARCHAR(50) NOT NULL,
  `dict_type` VARCHAR(50) NOT NULL,
  `status` INT DEFAULT 1,
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_dict_type` (`dict_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 数据字典表 (matches dict.py SysDict model)
CREATE TABLE IF NOT EXISTS `sys_dict` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `dict_type_id` INT UNSIGNED NOT NULL,
  `dict_label` VARCHAR(100) NOT NULL,
  `dict_value` VARCHAR(100) NOT NULL,
  `dict_sort` INT DEFAULT 0,
  `status` INT DEFAULT 1,
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_dict_type_id` (`dict_type_id`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- 2. 业务表
-- ============================================

-- 定制需求表 (matches custom_demand.py CustomDemand model)
CREATE TABLE IF NOT EXISTS `custom_demand` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `demand_code` VARCHAR(50) NOT NULL,
  `customer_name` VARCHAR(100) NOT NULL,
  `device_type` VARCHAR(50) NOT NULL,
  `spec_param` TEXT DEFAULT NULL,
  `design_require` TEXT DEFAULT NULL,
  `delivery_time` DATE DEFAULT NULL,
  `status` INT DEFAULT 1,
  `design_file` VARCHAR(500) DEFAULT NULL,
  `create_user` INT DEFAULT NULL,
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_demand_code` (`demand_code`),
  KEY `idx_customer_name` (`customer_name`),
  KEY `idx_device_type` (`device_type`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 工单主表 (matches work_order.py WorkOrder model)
CREATE TABLE IF NOT EXISTS `work_order` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `wo_code` VARCHAR(50) NOT NULL,
  `demand_id` INT DEFAULT NULL,
  `device_type` VARCHAR(50) NOT NULL,
  `device_serial` VARCHAR(100) DEFAULT NULL,
  `spec_params` TEXT DEFAULT NULL,
  `quantity` INT DEFAULT 1,
  `status` INT DEFAULT 1,
  `issue_time` DATETIME DEFAULT NULL,
  `complete_time` DATETIME DEFAULT NULL,
  `remark` TEXT DEFAULT NULL,
  `creator_id` INT DEFAULT NULL,
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_wo_code` (`wo_code`),
  KEY `idx_demand_id` (`demand_id`),
  KEY `idx_device_type` (`device_type`),
  KEY `idx_device_serial` (`device_serial`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 工单工序表 (matches work_order.py WorkOrderProcess model)
CREATE TABLE IF NOT EXISTS `work_order_process` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `wo_id` INT NOT NULL,
  `process_name` VARCHAR(50) NOT NULL,
  `process_order` INT DEFAULT 0,
  `status` INT DEFAULT 0,
  `start_time` DATETIME DEFAULT NULL,
  `end_time` DATETIME DEFAULT NULL,
  `operator_id` INT DEFAULT NULL,
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_wo_id` (`wo_id`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 非标部件表 (matches part.py NonStdPart model)
CREATE TABLE IF NOT EXISTS `non_std_part` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `part_code` VARCHAR(50) NOT NULL,
  `part_name` VARCHAR(100) NOT NULL,
  `part_type` VARCHAR(50) DEFAULT NULL,
  `spec` VARCHAR(100) DEFAULT NULL,
  `unit` VARCHAR(20) DEFAULT 'pcs',
  `stock` INT DEFAULT 0,
  `safety_stock` INT DEFAULT 0,
  `price` DECIMAL(10,2) DEFAULT 0,
  `supplier` VARCHAR(100) DEFAULT NULL,
  `remark` TEXT DEFAULT NULL,
  `creator_id` INT DEFAULT NULL,
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_part_code` (`part_code`),
  KEY `idx_part_name` (`part_name`),
  KEY `idx_part_type` (`part_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 库存表 (matches inventory.py Inventory model)
CREATE TABLE IF NOT EXISTS `inventory` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `part_id` INT NOT NULL,
  `warehouse` VARCHAR(50) DEFAULT '默认仓库',
  `quantity` INT DEFAULT 0,
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_part_id` (`part_id`),
  KEY `idx_warehouse` (`warehouse`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 库存流水表 (matches inventory.py InventoryTransaction model)
CREATE TABLE IF NOT EXISTS `inventory_transaction` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `part_id` INT NOT NULL,
  `transaction_type` VARCHAR(20) NOT NULL,
  `quantity` INT NOT NULL,
  `reference_type` VARCHAR(50) DEFAULT NULL,
  `reference_id` VARCHAR(50) DEFAULT NULL,
  `operator_id` INT DEFAULT NULL,
  `remark` TEXT DEFAULT NULL,
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_part_id` (`part_id`),
  KEY `idx_transaction_type` (`transaction_type`),
  KEY `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 报工记录表 (matches work_record.py WorkRecord model)
CREATE TABLE IF NOT EXISTS `work_record` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `wo_id` INT NOT NULL,
  `process_id` INT DEFAULT NULL,
  `part_id` INT DEFAULT NULL,
  `report_type` INT NOT NULL,
  `good_qty` INT DEFAULT 0,
  `bad_qty` INT DEFAULT 0,
  `bad_reason` VARCHAR(50) DEFAULT NULL,
  `worker_id` INT DEFAULT NULL,
  `report_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `scan_code` VARCHAR(100) DEFAULT NULL,
  `debug_param` TEXT DEFAULT NULL,
  `debug_result` VARCHAR(20) DEFAULT NULL,
  `remark` VARCHAR(500) DEFAULT NULL,
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_wo_id` (`wo_id`),
  KEY `idx_process_id` (`process_id`),
  KEY `idx_worker_id` (`worker_id`),
  KEY `idx_report_time` (`report_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 调试记录表 (matches debug_record.py DebugRecord model)
CREATE TABLE IF NOT EXISTS `debug_record` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `wo_id` INT DEFAULT NULL,
  `device_serial` VARCHAR(100) DEFAULT NULL,
  `debug_user_id` INT DEFAULT NULL,
  `debug_type` VARCHAR(20) NOT NULL,
  `debug_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `debug_param` TEXT DEFAULT NULL,
  `debug_problem` TEXT DEFAULT NULL,
  `solve_method` TEXT DEFAULT NULL,
  `debug_result` VARCHAR(20) NOT NULL,
  `re_debug_time` DATETIME DEFAULT NULL,
  `re_debug_record_id` INT DEFAULT NULL,
  `check_certificate` VARCHAR(500) DEFAULT NULL,
  `photos` VARCHAR(1000) DEFAULT NULL,
  `remark` VARCHAR(500) DEFAULT NULL,
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_wo_id` (`wo_id`),
  KEY `idx_device_serial` (`device_serial`),
  KEY `idx_debug_user_id` (`debug_user_id`),
  KEY `idx_debug_type` (`debug_type`),
  KEY `idx_debug_result` (`debug_result`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 设备追溯表 (matches trace.py DeviceTrace model)
CREATE TABLE IF NOT EXISTS `device_trace` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `device_serial` VARCHAR(100) NOT NULL,
  `demand_id` INT DEFAULT NULL,
  `wo_id` INT DEFAULT NULL,
  `part_list` TEXT DEFAULT NULL,
  `design_info` TEXT DEFAULT NULL,
  `debug_info` TEXT DEFAULT NULL,
  `delivery_time` DATETIME DEFAULT NULL,
  `delivery_address` VARCHAR(255) DEFAULT NULL,
  `logistics_info` VARCHAR(255) DEFAULT NULL,
  `after_sales_record` TEXT DEFAULT NULL,
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_device_serial` (`device_serial`),
  KEY `idx_demand_id` (`demand_id`),
  KEY `idx_wo_id` (`wo_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 异常上报表 (matches exception_report.py ExceptionReport model)
CREATE TABLE IF NOT EXISTS `exception_report` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `wo_id` INT DEFAULT NULL,
  `process_id` INT DEFAULT NULL,
  `exception_type` VARCHAR(50) NOT NULL,
  `exception_desc` VARCHAR(500) NOT NULL,
  `photos` VARCHAR(1000) DEFAULT NULL,
  `reporter_id` INT DEFAULT NULL,
  `status` INT DEFAULT 0,
  `handler_id` INT DEFAULT NULL,
  `handle_result` TEXT DEFAULT NULL,
  `handle_time` DATETIME DEFAULT NULL,
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_wo_id` (`wo_id`),
  KEY `idx_reporter_id` (`reporter_id`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 调试参数模板表 (matches debug_record.py DebugTemplate model)
CREATE TABLE IF NOT EXISTS `debug_template` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `template_name` VARCHAR(100) NOT NULL,
  `device_type` VARCHAR(50) NOT NULL,
  `parameters` TEXT NOT NULL,
  `remark` VARCHAR(500) DEFAULT NULL,
  `status` INT DEFAULT 1,
  `create_user` INT DEFAULT NULL,
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_device_type` (`device_type`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 操作日志表 (matches operation_log.py OperationLog model)
CREATE TABLE IF NOT EXISTS `operation_log` (
  `id` INT UNSIGNED NOT NULL AUTO_INCREMENT,
  `user_id` INT NOT NULL,
  `username` VARCHAR(50) NOT NULL,
  `operation` VARCHAR(100) NOT NULL,
  `module` VARCHAR(50) NOT NULL,
  `method` VARCHAR(50) DEFAULT NULL,
  `url` VARCHAR(255) DEFAULT NULL,
  `ip` VARCHAR(50) DEFAULT NULL,
  `param` TEXT DEFAULT NULL,
  `result` TEXT DEFAULT NULL,
  `status` INT DEFAULT 1,
  `error_msg` TEXT DEFAULT NULL,
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_module` (`module`),
  KEY `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================
-- 3. 初始数据
-- ============================================

-- 角色数据
INSERT INTO `role` (`role_name`, `role_code`, `role_type`, `status`) VALUES
('管理员', 'ADMIN', 1, 1),
('设计员', 'DESIGNER', 2, 1),
('采购员', 'PURCHASER', 2, 1),
('组装工', 'ASSEMBLER', 2, 1),
('调试工程师', 'DEBUGGER', 2, 1),
('生产主管', 'PRODUCTION', 2, 1);

-- 用户数据（首次登录后请立即修改密码）
-- 密码哈希需要在应用初始化时通过 init_db.py 生成
-- 这里不插入用户数据，由 init_db.py 负责创建默认管理员

-- 字典类型数据
INSERT INTO `sys_dict_type` (`dict_name`, `dict_type`, `status`) VALUES
('工单状态', 'work_order_status', 1),
('工序状态', 'process_status', 1),
('调试类型', 'debug_type', 1),
('调试结果', 'debug_result', 1),
('报工类型', 'report_type', 1),
('不良原因', 'bad_reason', 1),
('设备类型', 'device_type', 1),
('部件类型', 'part_type', 1);

-- 字典数据（通过 dict_type_id 关联，ID 需要根据实际插入顺序确定）
-- 建议通过应用初始化脚本插入字典数据
