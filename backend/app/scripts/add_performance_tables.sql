-- =====================================================
-- 绩效管理模块数据库脚本
-- 包含：工序工价表、绩效记录表
-- =====================================================

-- 1. 工序工价表
CREATE TABLE IF NOT EXISTS `process_price` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `process_name` VARCHAR(50) NOT NULL UNIQUE,
    `unit` VARCHAR(20) DEFAULT '件',
    `unit_price` DECIMAL(10,2) DEFAULT 0,
    `description` VARCHAR(500),
    `status` INT DEFAULT 1 COMMENT '1启用 0禁用',
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `update_time` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX `idx_process_name` (`process_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='工序工价表';

-- 2. 绩效记录表
CREATE TABLE IF NOT EXISTS `performance_record` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `worker_id` INT NOT NULL,
    `work_record_id` INT NOT NULL,
    `wo_id` INT NOT NULL,
    `process_id` INT,
    `process_name` VARCHAR(50),
    `good_qty` INT DEFAULT 0 COMMENT '合格数量',
    `bad_qty` INT DEFAULT 0 COMMENT '不良数量',
    `unit_price` DECIMAL(10,2) DEFAULT 0 COMMENT '工价',
    `amount` DECIMAL(10,2) DEFAULT 0 COMMENT '绩效金额',
    `bonus` DECIMAL(10,2) DEFAULT 0 COMMENT '奖金/扣款',
    `final_amount` DECIMAL(10,2) DEFAULT 0 COMMENT '最终金额',
    `calculate_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `remark` VARCHAR(500),
    `create_time` DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX `idx_worker_id` (`worker_id`),
    INDEX `idx_wo_id` (`wo_id`),
    INDEX `idx_work_record_id` (`work_record_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='绩效记录表';

-- =====================================================
-- 初始化工序工价数据（根据9步工序模板）
-- =====================================================
INSERT INTO `process_price` (`process_name`, `unit`, `unit_price`, `description`) VALUES
('设计', '批次', 50.00, '设计环节按批次计费'),
('采购', '批次', 30.00, '采购环节按批次计费'),
('加工', '件', 5.00, '加工环节按件数计费'),
('组装', '件', 8.00, '组装环节按件数计费'),
('初调', '小时', 20.00, '初调环节按工时计费'),
('老化', '小时', 15.00, '老化环节按工时计费'),
('精调', '小时', 25.00, '精调环节按工时计费'),
('校验', '件', 10.00, '校验环节按件数计费'),
('出厂', '批次', 20.00, '出厂环节按批次计费');
