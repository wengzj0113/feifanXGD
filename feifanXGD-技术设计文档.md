# 锂电池非标设备自研小工单系统

## 技术设计文档

| 版本 | 日期 | 更新说明 | 作者 |
|------|------|----------|------|
| v1.0 | 2026-04-12 | 初始版本，基于PRD文档生成 | - |

---

# 一、技术架构总览

## 1.1 系统架构图

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              表现层                                          │
├─────────────────────┬─────────────────────┬─────────────────────────────────┤
│   PC管理后台 (Vue3) │  微信小程序 (原生)   │       大屏看板 (Vue3+ECharts)   │
│   - 定制需求管理     │   - 组装报工        │       - 生产进度展示            │
│   - 工单管理        │   - 调试记录        │       - 调试状态监控            │
│   - 部件管理        │   - 异常上报        │       - 异常告警                 │
│   - 设备追溯        │   - 扫码识别        │       - 产量统计                 │
│   - 报表统计        │   - 我的待办        │                                 │
└─────────────────────┴─────────────────────┴─────────────────────────────────┘
                                          │
                                          ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              应用服务层                                       │
├───────────────┬───────────────┬───────────────┬───────────────┬─────────────┤
│  认证服务      │  工单服务      │  部件服务      │  调试服务      │  追溯服务   │
│  - JWT鉴权    │  - 定制需求    │  - 部件管理    │  - 调试记录    │  - 序列号   │
│  - 权限控制   │  - 工序拆分    │  - 库存管理    │  - 参数模板    │  - 全链路   │
│  - Token刷新  │  - 进度跟踪    │  - 齐套检查    │  - 闭环管理    │  - 报告导出 │
└───────────────┴───────────────┴───────────────┴───────────────┴─────────────┘
                                          │
                                          ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              数据访问层                                       │
├─────────────────────────────────┬───────────────────────────────────────────┤
│           MySQL 8.0              │              Redis 6.x                   │
│           主数据库                │              缓存/会话                      │
└─────────────────────────────────┴───────────────────────────────────────────┘
                                          │
                                          ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                              基础设施层                                       │
├───────────────┬───────────────┬───────────────┬───────────────┬─────────────┤
│   日志服务     │   文件存储     │   定时任务     │   二维码服务   │   消息服务   │
│   (结构化日志) │   (本地/S3)   │   (Celery)   │   (生成/解析)  │   (站内信)  │
└───────────────┴───────────────┴───────────────┴───────────────┴─────────────┘
```

## 1.2 技术选型

### 后端技术栈（Python方案）

| 组件 | 技术选型 | 版本 | 说明 |
|------|----------|------|------|
| 语言 | Python | 3.10+ | 高效开发，适合自用场景 |
| 框架 | FastAPI | 0.100+ | 高性能API框架，自动Swagger文档 |
| ORM | SQLAlchemy | 2.0+ | 数据库ORM，支持异步 |
| 缓存 | Redis | 6.x | 会话缓存、热点数据缓存 |
| 任务队列 | Celery | 5.3+ | 异步任务、定时任务 |
| 认证 | JWT | - | Token鉴权 |
| API文档 | Swagger/OpenAPI | 3.0 | 自动生成接口文档 |

### 前端技术栈

| 组件 | 技术选型 | 版本 | 说明 |
|------|----------|------|------|
| PC端框架 | Vue3 | 3.3+ | 组合式API |
| 构建工具 | Vite | 4.5+ | 快速构建 |
| UI框架 | Element Plus | 2.4+ | PC端组件库 |
| 状态管理 | Pinia | 2.1+ | Vue3状态管理 |
| 移动端 | 微信小程序 | - | 原生开发 |
| 大屏图表 | ECharts | 5.4+ | 数据可视化 |

### 数据库

| 组件 | 技术选型 | 版本 | 说明 |
|------|----------|------|------|
| 主数据库 | MySQL | 8.0 | 本地部署，数据私有化 |
| 缓存 | Redis | 6.x | 热点数据缓存 |

## 1.3 项目目录结构

```
feifanxgd/
├── backend/                          # 后端项目
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                   # FastAPI入口
│   │   ├── config.py                 # 配置管理
│   │   ├── database.py               # 数据库连接
│   │   ├── redis.py                 # Redis连接
│   │   ├── api/                     # API路由
│   │   │   ├── __init__.py
│   │   │   ├── auth.py              # 认证接口
│   │   │   ├── custom_demand.py     # 定制需求接口
│   │   │   ├── work_order.py        # 工单接口
│   │   │   ├── part.py              # 部件接口
│   │   │   ├── inventory.py         # 库存接口
│   │   │   ├── work_record.py       # 报工接口
│   │   │   ├── debug_record.py      # 调试接口
│   │   │   ├── trace.py             # 追溯接口
│   │   │   └── report.py            # 报表接口
│   │   ├── models/                  # 数据模型
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── custom_demand.py
│   │   │   ├── work_order.py
│   │   │   ├── part.py
│   │   │   ├── inventory.py
│   │   │   ├── work_record.py
│   │   │   └── debug_record.py
│   │   ├── schemas/                 # Pydantic模型
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── custom_demand.py
│   │   │   ├── work_order.py
│   │   │   └── ...
│   │   ├── services/                # 业务逻辑
│   │   │   ├── __init__.py
│   │   │   ├── auth_service.py
│   │   │   ├── custom_demand_service.py
│   │   │   └── ...
│   │   ├── core/                    # 核心配置
│   │   │   ├── __init__.py
│   │   │   ├── security.py          # 安全相关
│   │   │   ├── dependency.py        # 依赖注入
│   │   │   └── exceptions.py         # 异常定义
│   │   └── utils/                   # 工具函数
│   │       ├── __init__.py
│   │       ├── code_generator.py     # 编码生成器
│   │       └── qrcode.py            # 二维码工具
│   ├── tests/                       # 测试
│   ├── scripts/                     # 脚本
│   │   └── init_data.py             # 初始化数据
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/                        # PC前端项目
│   ├── src/
│   │   ├── api/                    # API调用
│   │   ├── assets/                 # 静态资源
│   │   ├── components/             # 公共组件
│   │   ├── router/                 # 路由配置
│   │   ├── stores/                 # Pinia状态
│   │   ├── utils/                  # 工具函数
│   │   ├── views/                  # 页面
│   │   │   ├── auth/               # 认证页面
│   │   │   ├── custom-demand/      # 定制需求
│   │   │   ├── work-order/         # 工单管理
│   │   │   ├── part/               # 部件管理
│   │   │   ├── debug/              # 调试管理
│   │   │   ├── trace/              # 设备追溯
│   │   │   ├── report/             # 报表中心
│   │   │   └── system/             # 系统管理
│   │   ├── App.vue
│   │   └── main.js
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
│
├── miniprogram/                     # 微信小程序
│   ├── pages/
│   │   ├── index/                   # 首页
│   │   ├── scan/                    # 扫码页面
│   │   ├── report/                  # 报工页面
│   │   ├── debug/                   # 调试页面
│   │   ├── my/                      # 我的
│   │   └── ...
│   ├── app.js
│   ├── app.json
│   └── app.wxss
│
├── screen/                          # 大屏看板
│   ├── src/
│   │   ├── views/
│   │   └── main.js
│   └── package.json
│
├── docs/                            # 文档
│   ├── PRD.md
│   ├── 技术设计文档.md
│   └── 数据库设计.md
│
└── docker-compose.yml               # Docker部署配置
```

---

# 二、数据库设计

## 2.1 ER图概述

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  sys_user   │────<│ sys_role    │     │  sys_dict   │
└─────────────┘     └─────────────┘     └─────────────┘
       │                                        │
       │                                        │
       ▼                                        │
┌─────────────┐     ┌─────────────┐            │
│custom_demand│────>│ work_order   │────────────┤
└─────────────┘     └─────────────┘            │
       │                   │                    │
       │                   │                    │
       ▼                   ▼                    │
┌─────────────┐     ┌─────────────┐            │
│non_std_part │────>│ wo_process  │            │
└─────────────┘     └─────────────┘            │
       │                   │                    │
       ▼                   ▼                    │
┌─────────────┐     ┌─────────────┐            │
│  inventory  │     │ work_record │────────────┘
└─────────────┘     └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │debug_record │
                    └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │device_trace │
                    └─────────────┘
```

## 2.2 数据表结构

### 2.2.1 基础表

#### sys_user（用户表）

```sql
CREATE TABLE `sys_user` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '用户ID',
  `username` VARCHAR(50) NOT NULL COMMENT '用户名',
  `password` VARCHAR(255) NOT NULL COMMENT '密码（BCrypt加密）',
  `real_name` VARCHAR(50) NOT NULL COMMENT '真实姓名',
  `phone` VARCHAR(20) NOT NULL COMMENT '手机号',
  `role_id` BIGINT UNSIGNED NOT NULL COMMENT '角色ID',
  `department` VARCHAR(50) DEFAULT NULL COMMENT '部门（设计、采购、组装、调试、管理）',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0禁用1启用）',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_username` (`username`),
  UNIQUE KEY `uk_phone` (`phone`),
  KEY `idx_role_id` (`role_id`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';
```

#### sys_role（角色表）

```sql
CREATE TABLE `sys_role` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '角色ID',
  `role_name` VARCHAR(50) NOT NULL COMMENT '角色名称',
  `role_code` VARCHAR(50) NOT NULL COMMENT '角色编码',
  `remark` VARCHAR(255) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_role_code` (`role_code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='角色表';

-- 初始数据
INSERT INTO `sys_role` (`role_name`, `role_code`, `remark`) VALUES
('管理员', 'ADMIN', '系统管理员'),
('设计员', 'DESIGNER', '负责定制需求录入和设计图纸上传'),
('采购员', 'PURCHASER', '负责部件采购管理'),
('组装工', 'ASSEMBLER', '负责设备组装报工'),
('调试工程师', 'DEBUGGER', '负责设备调试'),
('生产主管', 'PRODUCTION', '负责生产进度管理');
```

#### sys_permission（权限表）

```sql
CREATE TABLE `sys_permission` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '权限ID',
  `perm_name` VARCHAR(100) NOT NULL COMMENT '权限名称',
  `perm_code` VARCHAR(100) NOT NULL COMMENT '权限编码',
  `parent_id` BIGINT UNSIGNED DEFAULT 0 COMMENT '父权限ID',
  `type` TINYINT NOT NULL DEFAULT 1 COMMENT '类型（1菜单2按钮）',
  `sort` INT NOT NULL DEFAULT 0 COMMENT '排序',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_perm_code` (`perm_code`),
  KEY `idx_parent_id` (`parent_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='权限表';
```

#### sys_dict（数据字典表）

```sql
CREATE TABLE `sys_dict` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '字典ID',
  `dict_type` VARCHAR(50) NOT NULL COMMENT '字典类型',
  `dict_label` VARCHAR(100) NOT NULL COMMENT '字典标签',
  `dict_value` VARCHAR(100) NOT NULL COMMENT '字典值',
  `sort` INT NOT NULL DEFAULT 0 COMMENT '排序',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0禁用1启用）',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_dict_type` (`dict_type`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='数据字典表';

-- 初始数据
INSERT INTO `sys_dict` (`dict_type`, `dict_label`, `dict_value`, `sort`) VALUES
-- 工单状态
('work_order_status', '待设计', '0', 1),
('work_order_status', '设计完成', '1', 2),
('work_order_status', '已下发', '2', 3),
('work_order_status', '采购中', '3', 4),
('work_order_status', '组装中', '4', 5),
('work_order_status', '调试中', '5', 6),
('work_order_status', '调试合格', '6', 7),
('work_order_status', '出厂', '7', 8),
('work_order_status', '已交付', '8', 9),
-- 工序状态
('process_status', '未开始', '0', 1),
('process_status', '进行中', '1', 2),
('process_status', '已完成', '2', 3),
-- 调试类型
('debug_type', '初调', 'initial', 1),
('debug_type', '老化测试', 'aging', 2),
('debug_type', '精调', 'fine', 3),
('debug_type', '校验', 'check', 4),
-- 调试结果
('debug_result', '合格', 'pass', 1),
('debug_result', '不合格', 'fail', 2),
('debug_result', '待整改', 'pending', 3),
-- 报工类型
('report_type', '开工', '1', 1),
('report_type', '完工', '2', 2),
('report_type', '不良', '3', 3),
('report_type', '调试记录', '4', 4),
-- 不良原因
('bad_reason', '部件尺寸不符', 'size_mismatch', 1),
('bad_reason', '组装偏差', 'assembly_deviation', 2),
('bad_reason', '部件损坏', 'part_damaged', 3),
('bad_reason', '其他', 'other', 99),
-- 设备类型
('device_type', '化成分容设备', 'formation_cycling', 1),
('device_type', '检测设备', 'testing', 2),
('device_type', '其他', 'other', 99),
-- 部件类型
('part_type', '采购件', 'purchased', 1),
('part_type', '自制件', 'self_made', 2),
('part_type', '标准件', 'standard', 3);
```

#### sys_dict_type（字典类型表）

```sql
CREATE TABLE `sys_dict_type` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '类型ID',
  `dict_type` VARCHAR(50) NOT NULL COMMENT '字典类型',
  `dict_name` VARCHAR(100) NOT NULL COMMENT '字典名称',
  `remark` VARCHAR(255) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_dict_type` (`dict_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='字典类型表';

INSERT INTO `sys_dict_type` (`dict_type`, `dict_name`, `remark`) VALUES
('work_order_status', '工单状态', '工单的整体状态'),
('process_status', '工序状态', '工序的执行状态'),
('debug_type', '调试类型', '设备调试的类型'),
('debug_result', '调试结果', '调试结果'),
('report_type', '报工类型', '报工记录类型'),
('bad_reason', '不良原因', '组装不良原因'),
('device_type', '设备类型', '非标设备类型'),
('part_type', '部件类型', '非标部件类型');
```

### 2.2.2 业务表

#### custom_demand（定制需求表）

```sql
CREATE TABLE `custom_demand` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '需求ID',
  `demand_code` VARCHAR(50) NOT NULL COMMENT '需求编号（CD+日期+序号）',
  `customer_name` VARCHAR(100) NOT NULL COMMENT '客户名称',
  `device_type` VARCHAR(50) NOT NULL COMMENT '设备类型',
  `spec_param` TEXT COMMENT '非标参数（JSON格式）',
  `design_require` TEXT COMMENT '设计要求',
  `delivery_time` DATE NOT NULL COMMENT '交付时间',
  `status` TINYINT NOT NULL DEFAULT 0 COMMENT '状态（0待设计1设计完成2已下单）',
  `design_file` VARCHAR(500) DEFAULT NULL COMMENT '设计图纸路径',
  `create_user` BIGINT UNSIGNED NOT NULL COMMENT '创建人',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_demand_code` (`demand_code`),
  KEY `idx_customer_name` (`customer_name`),
  KEY `idx_device_type` (`device_type`),
  KEY `idx_status` (`status`),
  KEY `idx_delivery_time` (`delivery_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='定制需求表';
```

#### non_std_part（非标部件表）

```sql
CREATE TABLE `non_std_part` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '部件ID',
  `part_code` VARCHAR(50) NOT NULL COMMENT '部件编号',
  `part_name` VARCHAR(100) NOT NULL COMMENT '部件名称',
  `part_type` VARCHAR(20) NOT NULL COMMENT '部件类型（采购/自制）',
  `spec` VARCHAR(255) DEFAULT NULL COMMENT '部件规格',
  `unit` VARCHAR(20) DEFAULT NULL COMMENT '单位',
  `supplier` VARCHAR(100) DEFAULT NULL COMMENT '供应商',
  `stock_qty` DECIMAL(10,2) NOT NULL DEFAULT 0 COMMENT '库存数量',
  `safe_stock` DECIMAL(10,2) NOT NULL DEFAULT 5 COMMENT '安全库存',
  `related_demand_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '关联定制需求ID',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `status` TINYINT NOT NULL DEFAULT 0 COMMENT '状态（0待采购/自制1已入库2已使用）',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_part_code` (`part_code`),
  KEY `idx_part_name` (`part_name`),
  KEY `idx_part_type` (`part_type`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='非标部件表';
```

#### work_order（工单主表）

```sql
CREATE TABLE `work_order` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '工单ID',
  `wo_code` VARCHAR(50) NOT NULL COMMENT '工单编号（WO+日期+序号）',
  `demand_id` BIGINT UNSIGNED NOT NULL COMMENT '关联定制需求ID',
  `device_type` VARCHAR(50) NOT NULL COMMENT '设备类型',
  `device_serial` VARCHAR(50) NOT NULL COMMENT '设备序列号（SN+日期+序号）',
  `plan_qty` INT NOT NULL DEFAULT 1 COMMENT '计划数量',
  `start_time` DATE DEFAULT NULL COMMENT '计划开始时间',
  `end_time` DATE DEFAULT NULL COMMENT '计划结束时间',
  `actual_start_time` DATETIME DEFAULT NULL COMMENT '实际开始时间',
  `actual_end_time` DATETIME DEFAULT NULL COMMENT '实际结束时间',
  `status` TINYINT NOT NULL DEFAULT 0 COMMENT '工单状态',
  `priority` TINYINT NOT NULL DEFAULT 1 COMMENT '优先级（1低2中3高）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_user` BIGINT UNSIGNED NOT NULL COMMENT '创建人',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_wo_code` (`wo_code`),
  UNIQUE KEY `uk_device_serial` (`device_serial`),
  KEY `idx_demand_id` (`demand_id`),
  KEY `idx_device_type` (`device_type`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='工单主表';
```

#### wo_process（工单工序表）

```sql
CREATE TABLE `wo_process` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '工序ID',
  `wo_id` BIGINT UNSIGNED NOT NULL COMMENT '工单ID',
  `process_code` VARCHAR(50) NOT NULL COMMENT '工序编号',
  `process_name` VARCHAR(100) NOT NULL COMMENT '工序名称',
  `sort` INT NOT NULL DEFAULT 0 COMMENT '排序',
  `status` TINYINT NOT NULL DEFAULT 0 COMMENT '状态（0未开始1进行中2已完成）',
  `responsible_user_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '责任人ID',
  `plan_start_time` DATE DEFAULT NULL COMMENT '计划开始时间',
  `plan_end_time` DATE DEFAULT NULL COMMENT '计划结束时间',
  `actual_start_time` DATETIME DEFAULT NULL COMMENT '实际开始时间',
  `actual_finish_time` DATETIME DEFAULT NULL COMMENT '实际完成时间',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `idx_wo_id` (`wo_id`),
  KEY `idx_responsible_user_id` (`responsible_user_id`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='工单工序表';

-- 初始化工序模板
INSERT INTO `wo_process` (`process_code`, `process_name`, `sort`) VALUES
('DES001', '设计建模', 1),
('PUR001', '部件采购', 2),
('MFG001', '部件加工', 3),
('ASM001', '整机组装', 4),
('DBG001', '初调', 5),
('AGE001', '老化测试', 6),
('FDB001', '精调', 7),
('CHK001', '校验', 8),
('INS001', '出厂检查', 9);
```

#### work_record（报工记录表）

```sql
CREATE TABLE `work_record` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '记录ID',
  `wo_id` BIGINT UNSIGNED NOT NULL COMMENT '工单ID',
  `process_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '工序ID',
  `part_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '部件ID（组装报工用）',
  `report_type` TINYINT NOT NULL COMMENT '报工类型（1开工2完工3不良4调试记录）',
  `good_qty` INT NOT NULL DEFAULT 0 COMMENT '良品数',
  `bad_qty` INT NOT NULL DEFAULT 0 COMMENT '不良数',
  `bad_reason` VARCHAR(50) DEFAULT NULL COMMENT '不良原因',
  `worker_id` BIGINT UNSIGNED NOT NULL COMMENT '工人ID',
  `report_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '报工时间',
  `scan_code` VARCHAR(100) DEFAULT NULL COMMENT '扫码编码',
  `debug_param` TEXT COMMENT '调试参数（JSON）',
  `debug_result` VARCHAR(20) DEFAULT NULL COMMENT '调试结果',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_wo_id` (`wo_id`),
  KEY `idx_process_id` (`process_id`),
  KEY `idx_worker_id` (`worker_id`),
  KEY `idx_report_time` (`report_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='报工记录表';
```

#### debug_record（调试记录表）

```sql
CREATE TABLE `debug_record` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '调试ID',
  `wo_id` BIGINT UNSIGNED NOT NULL COMMENT '工单ID',
  `device_serial` VARCHAR(50) NOT NULL COMMENT '设备序列号',
  `debug_user_id` BIGINT UNSIGNED NOT NULL COMMENT '调试工程师ID',
  `debug_type` VARCHAR(20) NOT NULL COMMENT '调试类型',
  `debug_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '调试时间',
  `debug_param` TEXT COMMENT '调试参数（JSON格式）',
  `debug_problem` TEXT COMMENT '调试问题',
  `solve_method` TEXT COMMENT '解决方法',
  `debug_result` VARCHAR(20) NOT NULL COMMENT '调试结果（合格/不合格/待整改）',
  `re_debug_time` DATETIME DEFAULT NULL COMMENT '复调时间',
  `re_debug_record_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '关联原调试记录ID（复调用）',
  `check_certificate` VARCHAR(500) DEFAULT NULL COMMENT '校验证书路径',
  `photos` VARCHAR(1000) DEFAULT NULL COMMENT '调试照片路径（JSON数组）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `idx_wo_id` (`wo_id`),
  KEY `idx_device_serial` (`device_serial`),
  KEY `idx_debug_user_id` (`debug_user_id`),
  KEY `idx_debug_type` (`debug_type`),
  KEY `idx_debug_result` (`debug_result`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='调试记录表';
```

#### debug_template（调试参数模板表）

```sql
CREATE TABLE `debug_template` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '模板ID',
  `template_name` VARCHAR(100) NOT NULL COMMENT '模板名称',
  `device_type` VARCHAR(50) NOT NULL COMMENT '设备类型',
  `parameters` TEXT NOT NULL COMMENT '参数定义（JSON格式）',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0禁用1启用）',
  `create_user` BIGINT UNSIGNED NOT NULL COMMENT '创建人',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `idx_device_type` (`device_type`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='调试参数模板表';

-- 初始模板数据
INSERT INTO `debug_template` (`template_name`, `device_type`, `parameters`, `create_user`) VALUES
('化成分容设备标准调试参数', '化成分容设备', 
 '{"parameters": [{"name": "电压范围", "unit": "V", "default": "0-5"}, {"name": "充电电流", "unit": "A", "default": "0-10"}, {"name": "放电电流", "unit": "A", "default": "0-10"}, {"name": "温度", "unit": "℃", "default": "25±2"}, {"name": "循环次数", "unit": "次", "default": "10"}]}',
 1),
('检测设备标准调试参数', '检测设备',
 '{"parameters": [{"name": "检测精度", "unit": "%", "default": "0.1"}, {"name": "响应时间", "unit": "ms", "default": "100"}, {"name": "工作电压", "unit": "V", "default": "220"}]}',
 1);
```

#### inventory（库存表）

```sql
CREATE TABLE `inventory` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '库存ID',
  `part_id` BIGINT UNSIGNED NOT NULL COMMENT '部件ID',
  `stock_qty` DECIMAL(10,2) NOT NULL DEFAULT 0 COMMENT '库存数量',
  `warehouse` VARCHAR(50) DEFAULT NULL COMMENT '仓库位置',
  `batch_no` VARCHAR(50) DEFAULT NULL COMMENT '批次号',
  `in_time` DATETIME DEFAULT NULL COMMENT '入库时间',
  `out_time` DATETIME DEFAULT NULL COMMENT '出库时间',
  `related_wo_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '关联工单ID（出库用）',
  `operator` BIGINT UNSIGNED DEFAULT NULL COMMENT '操作人',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `idx_part_id` (`part_id`),
  KEY `idx_batch_no` (`batch_no`),
  KEY `idx_warehouse` (`warehouse`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='库存表';
```

#### inventory_transaction（库存流水表）

```sql
CREATE TABLE `inventory_transaction` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '流水ID',
  `part_id` BIGINT UNSIGNED NOT NULL COMMENT '部件ID',
  `transaction_type` TINYINT NOT NULL COMMENT '类型（1入库2出库）',
  `quantity` DECIMAL(10,2) NOT NULL COMMENT '数量',
  `before_qty` DECIMAL(10,2) NOT NULL COMMENT '变动前数量',
  `after_qty` DECIMAL(10,2) NOT NULL COMMENT '变动后数量',
  `related_wo_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '关联工单',
  `batch_no` VARCHAR(50) DEFAULT NULL COMMENT '批次号',
  `operator` BIGINT UNSIGNED NOT NULL COMMENT '操作人',
  `remark` VARCHAR(500) DEFAULT NULL COMMENT '备注',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_part_id` (`part_id`),
  KEY `idx_transaction_type` (`transaction_type`),
  KEY `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='库存流水表';
```

#### device_trace（设备追溯表）

```sql
CREATE TABLE `device_trace` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '追溯ID',
  `device_serial` VARCHAR(50) NOT NULL COMMENT '设备序列号',
  `demand_id` BIGINT UNSIGNED NOT NULL COMMENT '定制需求ID',
  `wo_id` BIGINT UNSIGNED NOT NULL COMMENT '工单ID',
  `part_list` TEXT COMMENT '所用部件清单（JSON格式）',
  `design_info` TEXT COMMENT '设计信息（JSON格式）',
  `debug_info` TEXT COMMENT '调试信息（JSON格式）',
  `delivery_time` DATETIME DEFAULT NULL COMMENT '交付时间',
  `delivery_address` VARCHAR(255) DEFAULT NULL COMMENT '交付地址',
  `logistics_info` VARCHAR(255) DEFAULT NULL COMMENT '物流信息',
  `after_sales_record` TEXT COMMENT '售后记录（JSON格式，可选）',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_device_serial` (`device_serial`),
  KEY `idx_demand_id` (`demand_id`),
  KEY `idx_wo_id` (`wo_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='设备追溯表';
```

#### exception_report（异常上报表）

```sql
CREATE TABLE `exception_report` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '异常ID',
  `wo_id` BIGINT UNSIGNED NOT NULL COMMENT '工单ID',
  `process_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '工序ID',
  `exception_type` VARCHAR(50) NOT NULL COMMENT '异常类型',
  `exception_desc` VARCHAR(500) NOT NULL COMMENT '异常描述',
  `photos` VARCHAR(1000) DEFAULT NULL COMMENT '异常照片',
  `reporter_id` BIGINT UNSIGNED NOT NULL COMMENT '上报人',
  `status` TINYINT NOT NULL DEFAULT 0 COMMENT '状态（0待处理1处理中2已解决）',
  `handler_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '处理人',
  `handle_result` TEXT COMMENT '处理结果',
  `handle_time` DATETIME DEFAULT NULL COMMENT '处理时间',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '上报时间',
  `update_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  KEY `idx_wo_id` (`wo_id`),
  KEY `idx_reporter_id` (`reporter_id`),
  KEY `idx_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='异常上报表';
```

#### operation_log（操作日志表）

```sql
CREATE TABLE `operation_log` (
  `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '日志ID',
  `user_id` BIGINT UNSIGNED NOT NULL COMMENT '用户ID',
  `username` VARCHAR(50) NOT NULL COMMENT '用户名',
  `operation` VARCHAR(100) NOT NULL COMMENT '操作名称',
  `module` VARCHAR(50) NOT NULL COMMENT '模块',
  `method` VARCHAR(50) DEFAULT NULL COMMENT '请求方法',
  `url` VARCHAR(255) DEFAULT NULL COMMENT '请求URL',
  `ip` VARCHAR(50) DEFAULT NULL COMMENT 'IP地址',
  `param` TEXT COMMENT '请求参数',
  `result` TEXT COMMENT '返回结果',
  `status` TINYINT NOT NULL DEFAULT 1 COMMENT '状态（0失败1成功）',
  `error_msg` TEXT COMMENT '错误信息',
  `create_time` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
  PRIMARY KEY (`id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_module` (`module`),
  KEY `idx_create_time` (`create_time`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='操作日志表';
```

### 2.2.3 初始化管理员账号

```sql
-- 初始化管理员账号（密码：admin123）
INSERT INTO `sys_user` (`username`, `password`, `real_name`, `phone`, `role_id`, `department`, `status`) VALUES
('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.xQJxN8gF8B8E.C', '系统管理员', '13800138000', 1, '管理', 1);
```

## 2.3 索引设计说明

| 表名 | 索引类型 | 说明 |
|------|----------|------|
| sys_user | uk_phone, uk_username | 手机号、用户名唯一登录 |
| sys_user | idx_role_id, idx_status | 角色筛选、状态筛选 |
| custom_demand | uk_demand_code | 需求编号唯一 |
| custom_demand | idx_customer_name, idx_status, idx_delivery_time | 多条件查询 |
| work_order | uk_wo_code, uk_device_serial | 工单号、设备序列号唯一 |
| work_order | idx_demand_id, idx_status | 需求关联、状态筛选 |
| wo_process | idx_wo_id | 工单工序查询 |
| non_std_part | uk_part_code | 部件编号唯一 |
| debug_record | idx_device_serial | 设备追溯查询 |
| inventory | idx_part_id | 库存查询 |

---

# 三、API接口详细设计

## 3.1 接口规范

### 3.1.1 基础规范

- **协议**：HTTP/HTTPS
- **数据格式**：JSON
- **字符编码**：UTF-8
- **认证方式**：JWT Bearer Token

### 3.1.2 请求规范

```
Headers:
  Content-Type: application/json
  Authorization: Bearer <token>  // 除登录接口外都需要
```

### 3.1.3 响应规范

```json
{
  "code": 200,           // 业务状态码
  "message": "success",  // 消息
  "data": {},            // 数据体
  "timestamp": 1712908800 // 时间戳
}
```

### 3.1.4 状态码定义

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未授权/Token失效 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

## 3.2 认证接口

### POST /api/auth/login
**手机号验证码登录**

Request:
```json
{
  "phone": "13800138000",
  "code": "123456"
}
```

Response:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refreshToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "expiresIn": 7200,
    "userInfo": {
      "id": 1,
      "username": "admin",
      "realName": "系统管理员",
      "phone": "13800138000",
      "roleId": 1,
      "roleName": "管理员",
      "department": "管理"
    }
  }
}
```

### POST /api/auth/refreshToken
**刷新Token**

Request:
```json
{
  "refreshToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

### GET /api/auth/userInfo
**获取当前用户信息**

Response:
```json
{
  "code": 200,
  "data": {
    "id": 1,
    "username": "admin",
    "realName": "系统管理员",
    "phone": "13800138000",
    "roleId": 1,
    "roleName": "管理员",
    "department": "管理",
    "permissions": ["*"]
  }
}
```

## 3.3 定制需求接口

### POST /api/customDemand/create
**创建定制需求**

Request:
```json
{
  "customerName": "宁德时代",
  "deviceType": "formation_cycling",
  "specParam": {
    "voltageRange": "0-5V",
    "currentRange": "0-10A",
    "dimensions": "2000x1500x1800mm"
  },
  "designRequire": "化成分容设备，需支持16通道同时测试",
  "deliveryTime": "2026-05-01"
}
```

Response:
```json
{
  "code": 200,
  "data": {
    "id": 1,
    "demandCode": "CD20260412001",
    "customerName": "宁德时代",
    "deviceType": "化成分容设备",
    "status": "0",
    "createTime": "2026-04-12 10:00:00"
  }
}
```

### GET /api/customDemand/list
**查询定制需求列表**

Query Parameters:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| customerName | string | 否 | 客户名称 |
| deviceType | string | 否 | 设备类型 |
| status | string | 否 | 状态 |
| startDate | string | 否 | 开始日期 |
| endDate | string | 否 | 结束日期 |
| page | int | 否 | 页码，默认1 |
| pageSize | int | 否 | 每页条数，默认20 |

Response:
```json
{
  "code": 200,
  "data": {
    "list": [
      {
        "id": 1,
        "demandCode": "CD20260412001",
        "customerName": "宁德时代",
        "deviceType": "formation_cycling",
        "deviceTypeName": "化成分容设备",
        "deliveryTime": "2026-05-01",
        "status": "0",
        "statusName": "待设计",
        "createTime": "2026-04-12 10:00:00"
      }
    ],
    "pagination": {
      "page": 1,
      "pageSize": 20,
      "total": 100,
      "totalPages": 5
    }
  }
}
```

### GET /api/customDemand/detail/{id}
**定制需求详情**

Response:
```json
{
  "code": 200,
  "data": {
    "id": 1,
    "demandCode": "CD20260412001",
    "customerName": "宁德时代",
    "deviceType": "formation_cycling",
    "deviceTypeName": "化成分容设备",
    "specParam": {},
    "designRequire": "化成分容设备，需支持16通道同时测试",
    "deliveryTime": "2026-05-01",
    "status": "0",
    "designFile": "/uploads/design/xxx.pdf",
    "createUser": 1,
    "createUserName": "系统管理员",
    "createTime": "2026-04-12 10:00:00",
    "workOrders": [
      {
        "id": 1,
        "woCode": "WO20260412001",
        "deviceSerial": "SN20260412001",
        "status": "0"
      }
    ]
  }
}
```

### POST /api/customDemand/updateStatus
**更新定制需求状态**

Request:
```json
{
  "id": 1,
  "status": "1"
}
```

## 3.4 工单接口

### POST /api/workOrder/create
**创建工单**

Request:
```json
{
  "demandId": 1,
  "deviceType": "formation_cycling",
  "planQty": 1,
  "startTime": "2026-04-15",
  "endTime": "2026-05-01",
  "priority": 2,
  "remark": "加急订单"
}
```

Response:
```json
{
  "code": 200,
  "data": {
    "id": 1,
    "woCode": "WO20260412001",
    "deviceSerial": "SN20260412001",
    "demandId": 1,
    "status": "0",
    "createTime": "2026-04-12 10:00:00"
  }
}
```

### GET /api/workOrder/list
**工单列表查询**

Query Parameters:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| woCode | string | 否 | 工单编号 |
| deviceSerial | string | 否 | 设备序列号 |
| status | string | 否 | 状态 |
| demandId | long | 否 | 定制需求ID |
| page | int | 否 | 页码 |
| pageSize | int | 否 | 每页条数 |

### POST /api/workOrder/issue
**下发工单**

Request:
```json
{
  "woId": 1
}
```

### GET /api/workOrder/detail/{id}
**工单详情**

Response:
```json
{
  "code": 200,
  "data": {
    "id": 1,
    "woCode": "WO20260412001",
    "deviceSerial": "SN20260412001",
    "demandId": 1,
    "customerName": "宁德时代",
    "deviceType": "formation_cycling",
    "planQty": 1,
    "startTime": "2026-04-15",
    "endTime": "2026-05-01",
    "actualStartTime": null,
    "actualEndTime": null,
    "status": "2",
    "statusName": "已下发",
    "priority": 2,
    "priorityName": "高",
    "remark": "加急订单",
    "processes": [
      {
        "id": 1,
        "processCode": "DES001",
        "processName": "设计建模",
        "sort": 1,
        "status": "0",
        "statusName": "未开始",
        "responsibleUserId": 2,
        "responsibleUserName": "张三"
      }
    ],
    "parts": [],
    "debugRecords": []
  }
}
```

### POST /api/workOrder/updateProcessStatus
**更新工序状态**

Request:
```json
{
  "processId": 1,
  "status": "1",
  "actualStartTime": "2026-04-15 09:00:00"
}
```

### GET /api/workOrder/scan/{code}
**扫码查询工单/设备信息**

Response:
```json
{
  "code": 200,
  "data": {
    "type": "workOrder",
    "workOrder": {
      "id": 1,
      "woCode": "WO20260412001",
      "deviceSerial": "SN20260412001",
      "customerName": "宁德时代",
      "deviceType": "化成分容设备",
      "status": "4",
      "currentProcess": {
        "id": 4,
        "processName": "整机组装",
        "status": "1"
      }
    },
    "parts": [],
    "processes": []
  }
}
```

## 3.5 部件管理接口

### POST /api/nonStdPart/create
**创建非标部件**

Request:
```json
{
  "partName": "电芯夹具",
  "partType": "purchased",
  "spec": "16通道夹具，镀金触点",
  "unit": "套",
  "supplier": "深圳XX供应商",
  "safeStock": 5,
  "relatedDemandId": 1
}
```

### GET /api/nonStdPart/list
**部件列表查询**

Query Parameters:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| partName | string | 否 | 部件名称 |
| partType | string | 否 | 部件类型 |
| status | string | 否 | 状态 |
| page | int | 否 | 页码 |
| pageSize | int | 否 | 每页条数 |

### GET /api/nonStdPart/detail/{id}
**部件详情**

## 3.6 库存接口

### POST /api/inventory/in
**部件入库**

Request:
```json
{
  "partId": 1,
  "quantity": 10,
  "warehouse": "A区-01",
  "batchNo": "BATCH20260412001"
}
```

### POST /api/inventory/out
**部件出库**

Request:
```json
{
  "partId": 1,
  "quantity": 2,
  "relatedWoId": 1,
  "warehouse": "A区-01"
}
```

### GET /api/inventory/check/{woId}
**工单部件齐套性检查**

Response:
```json
{
  "code": 200,
  "data": {
    "woId": 1,
    "complete": false,
    "parts": [
      {
        "partId": 1,
        "partName": "电芯夹具",
        "requiredQty": 2,
        "availableQty": 10,
        "sufficient": true
      },
      {
        "partId": 2,
        "partName": "控制板",
        "requiredQty": 1,
        "availableQty": 0,
        "sufficient": false
      }
    ],
    "missingParts": ["控制板"]
  }
}
```

## 3.7 报工接口

### POST /api/workRecord/report
**组装报工**

Request:
```json
{
  "woId": 1,
  "processId": 4,
  "partId": 1,
  "reportType": "2",
  "goodQty": 1,
  "badQty": 0,
  "scanCode": "PART20260412001"
}
```

### GET /api/workRecord/myList
**我的报工记录**

Query Parameters:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| startDate | string | 否 | 开始日期 |
| endDate | string | 否 | 结束日期 |
| page | int | 否 | 页码 |
| pageSize | int | 否 | 每页条数 |

## 3.8 调试接口

### POST /api/debugRecord/create
**提交调试记录**

Request:
```json
{
  "woId": 1,
  "deviceSerial": "SN20260412001",
  "debugType": "initial",
  "debugParam": {
    "voltageRange": "0-5V",
    "chargingCurrent": "5A",
    "dischargingCurrent": "5A",
    "temperature": "25℃",
    "cycleCount": 10
  },
  "debugProblem": "充电效率偏低",
  "solveMethod": "调整充电参数",
  "debugResult": "fail"
}
```

### POST /api/debugRecord/reDebug
**提交复调记录**

Request:
```json
{
  "originalDebugId": 1,
  "debugParam": {},
  "debugProblem": "已整改",
  "solveMethod": "参数调整完成",
  "debugResult": "pass",
  "checkCertificate": "/uploads/cert/xxx.pdf"
}
```

### GET /api/debugRecord/myList
**我的调试记录**

Query Parameters:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| woId | long | 否 | 工单ID |
| deviceSerial | string | 否 | 设备序列号 |
| debugType | string | 否 | 调试类型 |
| startDate | string | 否 | 开始日期 |
| endDate | string | 否 | 结束日期 |
| page | int | 否 | 页码 |
| pageSize | int | 否 | 每页条数 |

### POST /api/debugRecord/uploadCertificate
**上传校验证书**

Request: multipart/form-data
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| debugId | long | 是 | 调试记录ID |
| file | file | 是 | 证书文件 |

## 3.9 追溯接口

### GET /api/trace/detail/{deviceSerial}
**设备追溯详情**

Response:
```json
{
  "code": 200,
  "data": {
    "deviceSerial": "SN20260412001",
    "customerName": "宁德时代",
    "deviceType": "化成分容设备",
    "demand": {
      "demandCode": "CD20260412001",
      "specParam": {},
      "designRequire": "化成分容设备，需支持16通道同时测试"
    },
    "workOrder": {
      "woCode": "WO20260412001",
      "planStartTime": "2026-04-15",
      "planEndTime": "2026-05-01",
      "actualStartTime": "2026-04-15 09:00:00",
      "actualEndTime": null,
      "status": "4"
    },
    "processes": [],
    "parts": [
      {
        "partCode": "PART20260412001",
        "partName": "电芯夹具",
        "spec": "16通道夹具",
        "supplier": "深圳XX供应商",
        "usedQty": 2
      }
    ],
    "debugRecords": [],
    "deliveryInfo": null
  }
}
```

### GET /api/trace/export/{deviceSerial}
**导出追溯报告**

Response: PDF文件流

## 3.10 报表接口

### GET /api/report/production
**生产进度报表**

Query Parameters:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| startDate | string | 否 | 开始日期 |
| endDate | string | 否 | 结束日期 |
| deviceType | string | 否 | 设备类型 |

Response:
```json
{
  "code": 200,
  "data": {
    "summary": {
      "totalWo": 100,
      "completedWo": 80,
      "inProgressWo": 15,
      "pendingWo": 5,
      "completionRate": 80.0
    },
    "byStatus": [
      {"status": "0", "statusName": "待设计", "count": 5},
      {"status": "4", "statusName": "组装中", "count": 10},
      {"status": "6", "statusName": "调试合格", "count": 5}
    ],
    "byDeviceType": [
      {"deviceType": "化成分容设备", "total": 60, "completed": 50},
      {"deviceType": "检测设备", "total": 40, "completed": 30}
    ],
    "trend": [
      {"date": "2026-04-01", "completed": 5},
      {"date": "2026-04-02", "completed": 8}
    ]
  }
}
```

### GET /api/report/debug
**调试合格率报表**

### GET /api/report/demand
**定制需求交付报表**

### GET /api/report/inventory
**部件库存报表**

### GET /api/report/workerPerformance
**工人绩效报表**

## 3.11 系统管理接口

### GET /api/system/users
**用户列表**

### POST /api/system/users
**创建用户**

### PUT /api/system/users/{id}
**更新用户**

### DELETE /api/system/users/{id}
**删除用户**

### GET /api/system/roles
**角色列表**

### GET /api/system/dict/{type}
**数据字典查询**

---

# 四、前端页面设计

## 4.1 路由配置

```javascript
// router/index.js
const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/auth/Login.vue'),
    meta: { title: '登录', requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('@/layout/Layout.vue'),
    redirect: '/dashboard',
    children: [
      // 仪表盘
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/Index.vue'),
        meta: { title: '仪表盘' }
      },
      
      // 定制需求管理
      {
        path: 'custom-demand',
        name: 'CustomDemand',
        component: () => import('@/views/custom-demand/List.vue'),
        meta: { title: '定制需求' }
      },
      {
        path: 'custom-demand/create',
        name: 'CustomDemandCreate',
        component: () => import('@/views/custom-demand/Create.vue'),
        meta: { title: '新建需求' }
      },
      {
        path: 'custom-demand/:id',
        name: 'CustomDemandDetail',
        component: () => import('@/views/custom-demand/Detail.vue'),
        meta: { title: '需求详情' }
      },
      
      // 工单管理
      {
        path: 'work-order',
        name: 'WorkOrder',
        component: () => import('@/views/work-order/List.vue'),
        meta: { title: '工单管理' }
      },
      {
        path: 'work-order/create',
        name: 'WorkOrderCreate',
        component: () => import('@/views/work-order/Create.vue'),
        meta: { title: '创建工单' }
      },
      {
        path: 'work-order/:id',
        name: 'WorkOrderDetail',
        component: () => import('@/views/work-order/Detail.vue'),
        meta: { title: '工单详情' }
      },
      
      // 部件管理
      {
        path: 'part',
        name: 'Part',
        component: () => import('@/views/part/List.vue'),
        meta: { title: '部件管理' }
      },
      {
        path: 'part/inventory',
        name: 'Inventory',
        component: () => import('@/views/part/Inventory.vue'),
        meta: { title: '库存管理' }
      },
      
      // 调试管理
      {
        path: 'debug',
        name: 'Debug',
        component: () => import('@/views/debug/List.vue'),
        meta: { title: '调试记录' }
      },
      {
        path: 'debug/template',
        name: 'DebugTemplate',
        component: () => import('@/views/debug/Template.vue'),
        meta: { title: '调试模板' }
      },
      
      // 设备追溯
      {
        path: 'trace',
        name: 'Trace',
        component: () => import('@/views/trace/Index.vue'),
        meta: { title: '设备追溯' }
      },
      
      // 报表中心
      {
        path: 'report',
        name: 'Report',
        component: () => import('@/views/report/Index.vue'),
        meta: { title: '报表中心' }
      },
      
      // 系统管理
      {
        path: 'system/user',
        name: 'SystemUser',
        component: () => import('@/views/system/User.vue'),
        meta: { title: '用户管理' }
      },
      {
        path: 'system/role',
        name: 'SystemRole',
        component: () => import('@/views/system/Role.vue'),
        meta: { title: '角色管理' }
      },
      {
        path: 'system/dict',
        name: 'SystemDict',
        component: () => import('@/views/system/Dict.vue'),
        meta: { title: '数据字典' }
      }
    ]
  }
]
```

## 4.2 核心页面说明

### 4.2.1 仪表盘 (/dashboard)

```
┌─────────────────────────────────────────────────────────────────┐
│  生产概览                                                          │
├──────────────┬──────────────┬──────────────┬──────────────────────┤
│  总工单数      │  生产中       │  已完成       │  延期告警               │
│  156          │  23          │  128         │  5                    │
├──────────────┴──────────────┴──────────────┴──────────────────────┤
│  工单进度分布                                    工单类型分布        │
│  ┌────────────────────────────────┐    ┌─────────────────────┐    │
│  │  [环形图/柱状图]                 │    │  [饼图]              │    │
│  └────────────────────────────────┘    └─────────────────────┘    │
├─────────────────────────────────────────────────────────────────┤
│  最近工单进度                                                      │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │ WO20260412001 │ 宁德时代  │ 化成分容  │ ████████░░ 80% │ [详情]│ │
│  │ WO20260411001 │ 比亚迪    │ 检测设备  │ ██████████ 100%│ [详情]│ │
│  └─────────────────────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────────────────────┤
│  异常告警                                                          │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │ ⚠ 工单WO20260409延期，交付时间2026-04-10，已延期2天           │ │
│  │ ⚠ 部件"控制板"库存不足，当前0，安全库存5                      │ │
│  └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

### 4.2.2 定制需求列表 (/custom-demand)

```
┌─────────────────────────────────────────────────────────────────┐
│  定制需求管理                                    [+ 新增需求]        │
├─────────────────────────────────────────────────────────────────┤
│  客户名称：[_________] 设备类型：[▼全部____] 状态：[▼全部____] [查询] │
├─────────────────────────────────────────────────────────────────┤
│  需求编号    │ 客户名称  │ 设备类型     │ 交付时间  │ 状态      │ 操作  │
│  CD202604001│ 宁德时代  │ 化成分容设备  │ 2026-05-01│ 待设计    │[详情]│
│  CD202604002│ 比亚迪    │ 检测设备      │ 2026-05-15│ 设计完成  │[详情]│
│  CD202604003│ 亿纬锂能  │ 其他          │ 2026-06-01│ 已下单    │[详情]│
├─────────────────────────────────────────────────────────────────┤
│  « 上一页  第1/5页  下一页 »           每页20条  共100条          │
└─────────────────────────────────────────────────────────────────┘
```

### 4.2.3 工单详情 (/work-order/:id)

```
┌─────────────────────────────────────────────────────────────────┐
│  工单详情                                    [下发] [打印] [导出]  │
├─────────────────────────────────────────────────────────────────┤
│  基本信息                                                          │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │ 工单编号：WO20260412001    设备序列号：SN20260412001          │ │
│  │ 客户名称：宁德时代          设备类型：化成分容设备            │ │
│  │ 计划数量：1台/套            计划工期：2026-04-15 至 2026-05-01│ │
│  │ 当前状态：[███████░░░░░░░░░░] 组装中 50%                     │ │
│  └─────────────────────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────────────────────┤
│  工序进度                                                          │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │ □ 1. 设计建模          ○ 2. 部件采购      ○ 3. 部件加工       │ │
│  │ ● 4. 整机组装          ○ 5. 初调          ○ 6. 老化测试     │ │
│  │ ○ 7. 精调              ○ 8. 校验          ○ 9. 出厂检查     │ │
│  └─────────────────────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────────────────────┤
│  关联部件                                                          │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │ 部件编号    │ 部件名称   │ 规格        │ 需求数量 │ 状态        │ │
│  │ PART001    │ 电芯夹具   │ 16通道夹具   │ 2       │ 已使用       │ │
│  │ PART002    │ 控制板     │ MCU控制板    │ 1       │ 已使用       │ │
│  └─────────────────────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────────────────────┤
│  调试记录                                                          │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │ 调试类型  │ 调试时间      │ 调试结果  │ 操作                │ │
│  │ 初调      │ 2026-04-18   │ 不合格    │ [查看] [复调]       │ │
│  └─────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

### 4.2.4 设备追溯 (/trace)

```
┌─────────────────────────────────────────────────────────────────┐
│  设备追溯                                                          │
├─────────────────────────────────────────────────────────────────┤
│  设备序列号：[________________________] [查询]                      │
│                                                                  │
│  [扫码查询]                                                       │
├─────────────────────────────────────────────────────────────────┤
│  追溯详情                                                         │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │ 设备序列号：SN20260412001                                    │ │
│  │ 客户名称：宁德时代          设备类型：化成分容设备            │ │
│  │ 交付时间：2026-05-01        交付状态：已交付                  │ │
│  └─────────────────────────────────────────────────────────────┘ │
│                                                                  │
│  [基础信息] [部件清单] [工序记录] [调试记录] [交付信息]              │
│                                                                  │
│  部件清单                                                         │
│  ┌─────────────────────────────────────────────────────────────┐ │
│  │ 部件编号    │ 部件名称   │ 规格        │ 供应商      │ 使用数量│ │
│  │ PART001    │ 电芯夹具   │ 16通道夹具   │ 深圳XX     │ 2      │ │
│  │ PART002    │ 控制板     │ MCU控制板    │ 自制       │ 1      │ │
│  └─────────────────────────────────────────────────────────────┘ │
│                                                                  │
│  [导出追溯报告]                                                    │
└─────────────────────────────────────────────────────────────────┘
```

---

# 五、部署方案

## 5.1 本地部署方案（首选）

### 5.1.1 服务器要求

| 配置项 | 要求 | 说明 |
|--------|------|------|
| CPU | 2核+ | Intel i5/amd ryzen 5 同级 |
| 内存 | 4G+ | 建议8G |
| 存储 | 500G+ | 用于数据库、文件存储 |
| 系统 | Windows Server 2019 / Linux CentOS 7 | 推荐Linux |
| 网络 | 内网100M+ | 保证内网访问 |

### 5.1.2 部署步骤

#### Step 1: 环境准备

```bash
# Linux CentOS 7 - 安装依赖
sudo yum update -y
sudo yum install -y docker docker-compose git

# 启动Docker
sudo systemctl start docker
sudo systemctl enable docker
```

#### Step 2: 上传代码

```bash
# 创建项目目录
sudo mkdir -p /opt/feifanxgd
cd /opt/feifanxgd

# 使用docker-compose部署
sudo vim docker-compose.yml
```

#### Step 3: docker-compose.yml 配置

```yaml
version: '3.8'

services:
  mysql:
    image: mysql:8.0
    container_name: feifanxgd-mysql
    restart: always
    environment:
      MYSQL_ROOT_PASSWORD: feifanxgd@2026
      MYSQL_DATABASE: feifanxgd
      MYSQL_USER: feifanxgd
      MYSQL_PASSWORD: feifanxgd@2026
    ports:
      - "3306:3306"
    volumes:
      - mysql_data:/var/lib/mysql
      - ./sql:/docker-entrypoint-initdb.d
    command: --default-authentication-plugin=mysql_native_password

  redis:
    image: redis:6.2
    container_name: feifanxgd-redis
    restart: always
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  backend:
    image: python:3.10-slim
    container_name: feifanxgd-backend
    restart: always
    working_dir: /app
    volumes:
      - ./backend:/app
    ports:
      - "8000:8000"
    command: bash -c "pip install -r requirements.txt && uvicorn app.main:app --host 0.0.0.0 --port 8000"
    depends_on:
      - mysql
      - redis

  frontend:
    image: nginx:alpine
    container_name: feifanxgd-frontend
    restart: always
    volumes:
      - ./frontend/dist:/usr/share/nginx/html
      - ./frontend/nginx.conf:/etc/nginx/conf.d/default.conf
    ports:
      - "80:80"
    depends_on:
      - backend

volumes:
  mysql_data:
  redis_data:
```

#### Step 4: 初始化数据库

```bash
# 导入SQL脚本
docker exec -i feifanxgd-mysql mysql -ufeifanxgd -pfeifanxgd@2026 feifanxgd < sql/init.sql
```

#### Step 5: 配置内网穿透（小程序用）

```bash
# frp内网穿透配置 (frpc.ini)
[common]
server_addr = 你的公网服务器IP
server_port = 7000

[ssh]
type = tcp
local_ip = 127.0.0.1
local_port = 8000
remote_port = 8000

[web]
type = http
local_port = 80
custom_domains = yourdomain.com
```

### 5.1.3 访问地址

| 服务 | 地址 | 说明 |
|------|------|------|
| PC管理端 | http://服务器IP | 内网访问 |
| API文档 | http://服务器IP:8000/docs | Swagger文档 |
| 大屏看板 | http://服务器IP/screen | 大屏展示 |
| 小程序 | 通过内网穿透域名访问 | 工人扫码报工 |

## 5.2 小程序配置

### 5.2.1 小程序app.json

```json
{
  "pages": [
    "pages/index/index",
    "pages/scan/index",
    "pages/report/index",
    "pages/debug/index",
    "pages/my/index"
  ],
  "window": {
    "navigationBarTitleText": "飞凡工单",
    "enablePullDownRefresh": true
  },
  "tabBar": {
    "color": "#999999",
    "selectedColor": "#1890ff",
    "backgroundColor": "#ffffff",
    "list": [
      {
        "pagePath": "pages/index/index",
        "text": "首页"
      },
      {
        "pagePath": "pages/scan/index",
        "text": "扫码"
      },
      {
        "pagePath": "pages/my/index",
        "text": "我的"
      }
    ]
  },
  "networkTimeout": {
    "request": 10000,
    "connectSocket": 10000
  }
}
```

### 5.2.2 小程序请求封装

```javascript
// utils/request.js
const baseUrl = 'http://内网穿透域名/api';

function request(url, options = {}) {
  const token = wx.getStorageSync('token');
  
  return new Promise((resolve, reject) => {
    wx.request({
      url: baseUrl + url,
      header: {
        'Content-Type': 'application/json',
        'Authorization': token ? `Bearer ${token}` : ''
      },
      ...options,
      success: (res) => {
        if (res.data.code === 200) {
          resolve(res.data.data);
        } else if (res.data.code === 401) {
          wx.redirectTo({ url: '/pages/login/index' });
        } else {
          wx.showToast({ title: res.data.message, icon: 'none' });
          reject(res.data);
        }
      },
      fail: (err) => {
        wx.showToast({ title: '网络请求失败', icon: 'none' });
        reject(err);
      }
    });
  });
}

module.exports = { request };
```

---

# 六、运维手册

## 6.1 日常运维

### 6.1.1 数据备份

```bash
# 每日自动备份脚本 (backup.sh)
#!/bin/bash
BACKUP_DIR=/opt/feifanxgd/backups
DATE=$(date +%Y%m%d)

# 备份数据库
docker exec feifanxgd-mysql mysqldump -ufeifanxgd -pfeifanxgd@2026 feifanxgd > $BACKUP_DIR/feifanxgd_$DATE.sql

# 备份文件
tar -czf $BACKUP_DIR/files_$DATE.tar.gz /opt/feifanxgd/uploads

# 保留30天
find $BACKUP_DIR -name "*.sql" -mtime +30 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +30 -delete
```

### 6.1.2 日志查看

```bash
# 查看后端日志
docker logs -f feifanxgd-backend

# 查看Nginx访问日志
docker exec feifanxgd-frontend tail -f /var/log/nginx/access.log

# 查看MySQL慢查询日志
docker exec feifanxgd-mysql cat /var/log/mysql/slow.log
```

### 6.1.3 服务重启

```bash
# 重启所有服务
cd /opt/feifanxgd
docker-compose restart

# 重启单个服务
docker-compose restart backend

# 查看服务状态
docker-compose ps
```

## 6.2 故障排查

### 6.2.1 常见问题

| 问题 | 可能原因 | 解决方案 |
|------|----------|----------|
| 小程序无法访问 | 内网穿透故障 | 检查frp服务状态，确认公网端口开放 |
| 扫码无响应 | 摄像头权限 | 确认小程序已授权摄像头 |
| 报工失败 | Token过期 | 重新登录获取Token |
| 报表加载慢 | 数据量过大 | 联系管理员优化索引或归档历史数据 |

### 6.2.2 健康检查

```bash
# 检查服务健康状态
curl http://localhost:8000/health

# 检查数据库连接
docker exec feifanxgd-mysql mysql -ufeifanxgd -pfeifanxgd@2026 -e "SELECT 1"

# 检查Redis连接
docker exec feifanxgd-redis redis-cli ping
```

---

# 七、附录

## 7.1 编码规则

| 编码类型 | 规则 | 示例 |
|----------|------|------|
| 需求编号 | CD+YYYYMMDD+3位序号 | CD20260412001 |
| 工单编号 | WO+YYYYMMDD+3位序号 | WO20260412001 |
| 设备序列号 | SN+YYYYMMDD+3位序号 | SN20260412001 |
| 部件编号 | PART+YYYYMMDD+3位序号 | PART20260412001 |

## 7.2 微信小程序AppID配置

```
AppID: wx1234567890abcdef
AppSecret: **********************
```

## 7.3 版本历史

| 版本 | 日期 | 更新内容 | 作者 |
|------|------|----------|------|
| v1.0 | 2026-04-12 | 初始版本 | - |

---

> 文档版本：v1.0
> 最后更新：2026-04-12
