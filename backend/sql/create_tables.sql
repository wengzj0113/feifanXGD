-- 飞凡MES系统 - 完整数据库结构（与 SQLAlchemy Models 对齐）
-- 执行: mysql -u root -p feifanxgd < sql/create_tables.sql

-- 角色表 (matches user.py Role model)
CREATE TABLE IF NOT EXISTS `role` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `role_name` VARCHAR(50) NOT NULL,
    `role_code` VARCHAR(50) NOT NULL,
    `role_type` VARCHAR(20) DEFAULT 'custom',
    `permissions` VARCHAR(1000) DEFAULT NULL,
    `remark` VARCHAR(500) DEFAULT NULL,
    `status` INT DEFAULT 1,
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY `uk_role_code` (`role_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 用户表 (matches user.py User model)
CREATE TABLE IF NOT EXISTS `user` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `username` VARCHAR(50) NOT NULL,
    `password_hash` VARCHAR(255) NOT NULL,
    `real_name` VARCHAR(50) NOT NULL,
    `phone` VARCHAR(11) NOT NULL,
    `email` VARCHAR(100) DEFAULT NULL,
    `role_id` INT NOT NULL,
    `department` VARCHAR(50) DEFAULT NULL,
    `remark` VARCHAR(500) DEFAULT NULL,
    `force_password_change` TINYINT(1) DEFAULT 0,
    `status` INT DEFAULT 1,
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY `uk_username` (`username`),
    UNIQUE KEY `uk_phone` (`phone`),
    KEY `idx_role_id` (`role_id`),
    KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 定制需求表 (matches custom_demand.py CustomDemand model)
CREATE TABLE IF NOT EXISTS `custom_demand` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `demand_code` VARCHAR(50) NOT NULL,
    `customer_name` VARCHAR(100) NOT NULL,
    `device_type` VARCHAR(50) NOT NULL,
    `spec_param` TEXT DEFAULT NULL,
    `design_require` TEXT DEFAULT NULL,
    `delivery_time` DATE DEFAULT NULL,
    `status` INT DEFAULT 1,
    `design_file` VARCHAR(500) DEFAULT NULL,
    `create_user` INT DEFAULT NULL,
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY `uk_demand_code` (`demand_code`),
    KEY `idx_customer_name` (`customer_name`),
    KEY `idx_device_type` (`device_type`),
    KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 工单表 (matches work_order.py WorkOrder model)
CREATE TABLE IF NOT EXISTS `work_order` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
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
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY `uk_wo_code` (`wo_code`),
    KEY `idx_demand_id` (`demand_id`),
    KEY `idx_device_type` (`device_type`),
    KEY `idx_device_serial` (`device_serial`),
    KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 工单工序表 (matches work_order.py WorkOrderProcess model)
CREATE TABLE IF NOT EXISTS `work_order_process` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `wo_id` INT NOT NULL,
    `process_name` VARCHAR(50) NOT NULL,
    `process_order` INT DEFAULT 0,
    `status` INT DEFAULT 0,
    `start_time` DATETIME DEFAULT NULL,
    `end_time` DATETIME DEFAULT NULL,
    `operator_id` INT DEFAULT NULL,
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    KEY `idx_wo_id` (`wo_id`),
    KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 非标部件表 (matches part.py NonStdPart model)
CREATE TABLE IF NOT EXISTS `non_std_part` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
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
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY `uk_part_code` (`part_code`),
    KEY `idx_part_name` (`part_name`),
    KEY `idx_part_type` (`part_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 库存表 (matches inventory.py Inventory model)
CREATE TABLE IF NOT EXISTS `inventory` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `part_id` INT NOT NULL,
    `warehouse` VARCHAR(50) DEFAULT '默认仓库',
    `quantity` INT DEFAULT 0,
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    KEY `idx_part_id` (`part_id`),
    KEY `idx_warehouse` (`warehouse`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 库存流水表 (matches inventory.py InventoryTransaction model)
CREATE TABLE IF NOT EXISTS `inventory_transaction` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `part_id` INT NOT NULL,
    `transaction_type` VARCHAR(20) NOT NULL,
    `quantity` INT NOT NULL,
    `reference_type` VARCHAR(50) DEFAULT NULL,
    `reference_id` VARCHAR(50) DEFAULT NULL,
    `operator_id` INT DEFAULT NULL,
    `remark` TEXT DEFAULT NULL,
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    KEY `idx_part_id` (`part_id`),
    KEY `idx_transaction_type` (`transaction_type`),
    KEY `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 调试记录表 (matches debug_record.py DebugRecord model)
CREATE TABLE IF NOT EXISTS `debug_record` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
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
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    KEY `idx_wo_id` (`wo_id`),
    KEY `idx_device_serial` (`device_serial`),
    KEY `idx_debug_user_id` (`debug_user_id`),
    KEY `idx_debug_type` (`debug_type`),
    KEY `idx_debug_result` (`debug_result`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 报工记录表 (matches work_record.py WorkRecord model)
CREATE TABLE IF NOT EXISTS `work_record` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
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
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    KEY `idx_wo_id` (`wo_id`),
    KEY `idx_process_id` (`process_id`),
    KEY `idx_worker_id` (`worker_id`),
    KEY `idx_report_time` (`report_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 设备追溯表 (matches trace.py DeviceTrace model)
CREATE TABLE IF NOT EXISTS `device_trace` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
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
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY `uk_device_serial` (`device_serial`),
    KEY `idx_demand_id` (`demand_id`),
    KEY `idx_wo_id` (`wo_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 字典类型表 (matches dict.py SysDictType model)
CREATE TABLE IF NOT EXISTS `sys_dict_type` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `dict_name` VARCHAR(50) NOT NULL,
    `dict_type` VARCHAR(50) NOT NULL,
    `status` INT DEFAULT 1,
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY `uk_dict_type` (`dict_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 字典表 (matches dict.py SysDict model)
CREATE TABLE IF NOT EXISTS `sys_dict` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `dict_type_id` INT NOT NULL,
    `dict_label` VARCHAR(100) NOT NULL,
    `dict_value` VARCHAR(100) NOT NULL,
    `dict_sort` INT DEFAULT 0,
    `status` INT DEFAULT 1,
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    KEY `idx_dict_type_id` (`dict_type_id`),
    KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 操作日志表 (matches operation_log.py OperationLog model)
CREATE TABLE IF NOT EXISTS `operation_log` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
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
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    KEY `idx_user_id` (`user_id`),
    KEY `idx_module` (`module`),
    KEY `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 异常上报表 (matches exception_report.py ExceptionReport model)
CREATE TABLE IF NOT EXISTS `exception_report` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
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
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    KEY `idx_wo_id` (`wo_id`),
    KEY `idx_reporter_id` (`reporter_id`),
    KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 调试参数模板表 (matches debug_record.py DebugTemplate model)
CREATE TABLE IF NOT EXISTS `debug_template` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `template_name` VARCHAR(100) NOT NULL,
    `device_type` VARCHAR(50) NOT NULL,
    `parameters` TEXT NOT NULL,
    `remark` VARCHAR(500) DEFAULT NULL,
    `status` INT DEFAULT 1,
    `create_user` INT DEFAULT NULL,
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    KEY `idx_device_type` (`device_type`),
    KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 初始化角色
INSERT INTO `role` (`role_name`, `role_code`, `role_type`, `status`) VALUES
('管理员', 'ADMIN', 1, 1),
('设计员', 'DESIGNER', 2, 1),
('采购员', 'PURCHASER', 2, 1),
('组装工', 'ASSEMBLER', 2, 1),
('调试工程师', 'DEBUGGER', 2, 1),
('生产主管', 'PRODUCTION', 2, 1)
ON DUPLICATE KEY UPDATE role_name = VALUES(role_name);

-- 初始化字典类型
INSERT INTO `sys_dict_type` (`dict_name`, `dict_type`, `status`) VALUES
('设备类型', 'device_type', 1),
('工单状态', 'work_order_status', 1),
('调试类型', 'debug_type', 1),
('调试结果', 'debug_result', 1),
('报工类型', 'report_type', 1),
('不良原因', 'bad_reason', 1),
('部件类型', 'part_type', 1),
('工序状态', 'process_status', 1)
ON DUPLICATE KEY UPDATE dict_name = VALUES(dict_name);

-- 设备类型字典项
SET @device_type_tid = (SELECT id FROM sys_dict_type WHERE dict_type = 'device_type' LIMIT 1);
INSERT INTO `sys_dict` (`dict_type_id`, `dict_label`, `dict_value`, `dict_sort`, `status`) VALUES
(@device_type_tid, '化成分容设备', 'formation_cycling', 1, 1),
(@device_type_tid, '检测设备', 'testing', 2, 1),
(@device_type_tid, '其他', 'other', 99, 1)
ON DUPLICATE KEY UPDATE dict_label = VALUES(dict_label);

-- 工单状态字典项
SET @wo_status_tid = (SELECT id FROM sys_dict_type WHERE dict_type = 'work_order_status' LIMIT 1);
INSERT INTO `sys_dict` (`dict_type_id`, `dict_label`, `dict_value`, `dict_sort`, `status`) VALUES
(@wo_status_tid, '待设计', '0', 1, 1),
(@wo_status_tid, '设计完成', '1', 2, 1),
(@wo_status_tid, '已下发', '2', 3, 1),
(@wo_status_tid, '采购中', '3', 4, 1),
(@wo_status_tid, '组装中', '4', 5, 1),
(@wo_status_tid, '调试中', '5', 6, 1),
(@wo_status_tid, '调试合格', '6', 7, 1),
(@wo_status_tid, '出厂', '7', 8, 1),
(@wo_status_tid, '已交付', '8', 9, 1)
ON DUPLICATE KEY UPDATE dict_label = VALUES(dict_label);

-- 调试类型字典项
SET @debug_type_tid = (SELECT id FROM sys_dict_type WHERE dict_type = 'debug_type' LIMIT 1);
INSERT INTO `sys_dict` (`dict_type_id`, `dict_label`, `dict_value`, `dict_sort`, `status`) VALUES
(@debug_type_tid, '初调', 'initial', 1, 1),
(@debug_type_tid, '老化测试', 'aging', 2, 1),
(@debug_type_tid, '精调', 'fine', 3, 1),
(@debug_type_tid, '校验', 'check', 4, 1)
ON DUPLICATE KEY UPDATE dict_label = VALUES(dict_label);

-- 调试结果字典项
SET @debug_result_tid = (SELECT id FROM sys_dict_type WHERE dict_type = 'debug_result' LIMIT 1);
INSERT INTO `sys_dict` (`dict_type_id`, `dict_label`, `dict_value`, `dict_sort`, `status`) VALUES
(@debug_result_tid, '合格', 'pass', 1, 1),
(@debug_result_tid, '不合格', 'fail', 2, 1),
(@debug_result_tid, '待整改', 'pending', 3, 1)
ON DUPLICATE KEY UPDATE dict_label = VALUES(dict_label);

-- 报工类型字典项
SET @report_type_tid = (SELECT id FROM sys_dict_type WHERE dict_type = 'report_type' LIMIT 1);
INSERT INTO `sys_dict` (`dict_type_id`, `dict_label`, `dict_value`, `dict_sort`, `status`) VALUES
(@report_type_tid, '开工', '1', 1, 1),
(@report_type_tid, '完工', '2', 2, 1),
(@report_type_tid, '不良', '3', 3, 1),
(@report_type_tid, '调试记录', '4', 4, 1)
ON DUPLICATE KEY UPDATE dict_label = VALUES(dict_label);

-- 部件类型字典项
SET @part_type_tid = (SELECT id FROM sys_dict_type WHERE dict_type = 'part_type' LIMIT 1);
INSERT INTO `sys_dict` (`dict_type_id`, `dict_label`, `dict_value`, `dict_sort`, `status`) VALUES
(@part_type_tid, '采购件', 'purchased', 1, 1),
(@part_type_tid, '自制件', 'self_made', 2, 1),
(@part_type_tid, '标准件', 'standard', 3, 1)
ON DUPLICATE KEY UPDATE dict_label = VALUES(dict_label);

-- 注意：默认管理员用户由 init_db.py 脚本创建（自动生成随机密码）
SELECT 'Database tables created successfully! Run init_db.py to create default admin user.' AS status;

-- 校验证书表 (matches calibration_certificate.py CalibrationCertificate model)
CREATE TABLE IF NOT EXISTS `calibration_certificate` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `device_serial` VARCHAR(100) NOT NULL,
    `wo_id` INT DEFAULT NULL,
    `certificate_no` VARCHAR(100) NOT NULL,
    `calibration_date` DATETIME NOT NULL,
    `calibration_org` VARCHAR(200) DEFAULT NULL,
    `result` VARCHAR(20) NOT NULL COMMENT 'pass/fail/pending',
    `accuracy_class` VARCHAR(50) DEFAULT NULL,
    `file_path` VARCHAR(500) DEFAULT NULL,
    `file_name` VARCHAR(200) DEFAULT NULL,
    `valid_until` DATETIME DEFAULT NULL,
    `calibrator` VARCHAR(100) DEFAULT NULL,
    `reviewer` VARCHAR(100) DEFAULT NULL,
    `remark` VARCHAR(500) DEFAULT NULL,
    `status` INT DEFAULT 1 COMMENT '0-无效 1-有效',
    `creator_id` INT DEFAULT NULL,
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY `uk_device_serial` (`device_serial`),
    UNIQUE KEY `uk_certificate_no` (`certificate_no`),
    KEY `idx_wo_id` (`wo_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='校验证书表';

-- 供应商表 (matches purchase.py Supplier model)
CREATE TABLE IF NOT EXISTS `supplier` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `supplier_code` VARCHAR(50) NOT NULL,
    `name` VARCHAR(100) NOT NULL,
    `contact` VARCHAR(50) DEFAULT NULL,
    `phone` VARCHAR(20) DEFAULT NULL,
    `email` VARCHAR(100) DEFAULT NULL,
    `address` VARCHAR(200) DEFAULT NULL,
    `products` VARCHAR(500) DEFAULT NULL,
    `status` VARCHAR(20) DEFAULT 'active' COMMENT 'active/suspended/terminated',
    `remark` VARCHAR(500) DEFAULT NULL,
    `creator_id` INT DEFAULT NULL,
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY `uk_supplier_code` (`supplier_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='供应商表';

-- 采购订单表 (matches purchase.py PurchaseOrder model)
CREATE TABLE IF NOT EXISTS `purchase_order` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `po_code` VARCHAR(50) NOT NULL,
    `supplier_id` INT DEFAULT NULL,
    `supplier_name` VARCHAR(100) DEFAULT NULL,
    `po_type` VARCHAR(20) NOT NULL DEFAULT 'parts' COMMENT 'parts/materials/equipment',
    `amount` INT DEFAULT 0,
    `currency` VARCHAR(10) DEFAULT 'CNY',
    `order_date` DATETIME DEFAULT NULL,
    `expected_date` DATETIME DEFAULT NULL,
    `actual_date` DATETIME DEFAULT NULL,
    `status` VARCHAR(20) NOT NULL DEFAULT 'draft' COMMENT 'draft/submitted/confirmed/shipped/received/cancelled',
    `payment_status` VARCHAR(20) DEFAULT 'unpaid' COMMENT 'unpaid/partial/paid',
    `contact` VARCHAR(50) DEFAULT NULL,
    `phone` VARCHAR(20) DEFAULT NULL,
    `delivery_address` VARCHAR(200) DEFAULT NULL,
    `remark` VARCHAR(500) DEFAULT NULL,
    `creator_id` INT DEFAULT NULL,
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY `uk_po_code` (`po_code`),
    KEY `idx_supplier_id` (`supplier_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='采购订单表';

-- 采购订单明细表 (matches purchase.py PurchaseOrderItem model)
CREATE TABLE IF NOT EXISTS `purchase_order_item` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `po_id` INT NOT NULL,
    `part_id` INT DEFAULT NULL,
    `part_code` VARCHAR(50) DEFAULT NULL,
    `part_name` VARCHAR(100) DEFAULT NULL,
    `spec` VARCHAR(100) DEFAULT NULL,
    `unit` VARCHAR(20) DEFAULT '个',
    `quantity` INT NOT NULL DEFAULT 1,
    `received_qty` INT DEFAULT 0,
    `unit_price` INT DEFAULT 0,
    `subtotal` INT DEFAULT 0,
    `remark` VARCHAR(500) DEFAULT NULL,
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    KEY `idx_po_id` (`po_id`),
    KEY `idx_part_id` (`part_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='采购订单明细表';
