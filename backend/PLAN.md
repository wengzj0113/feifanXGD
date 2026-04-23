# 抢单工单管理功能 - 实现计划

## 需求概述

| # | 需求 | 实现方式 |
|---|------|---------|
| 1 | 工单创建时锁定核定工时 | WorkOrder 新增 `estimated_hours` + `hours_locked` 字段，创建后不可修改 |
| 2 | 发布后进入公开工单池 | WorkOrder 新增 `is_published` 字段，发布后前端可查工单池列表 |
| 3 | 员工抢单 | WorkOrder 新增 `grab_user_id`，同一用户不可重复抢 |
| 4 | 提交报工申请 | 新建 `work_report` 表记录报工 |
| 5 | 质检负责人审核 | 新建 `work_report_approval` 表处理审核流程 |
| 6 | 审核通过自动完成工单 | 审核通过后更新 WorkOrder.status=6 |

## 一、数据表设计

### 1. work_order 表扩展（ALTER）

```sql
ALTER TABLE work_order
  ADD COLUMN estimated_hours DECIMAL(10,2) DEFAULT NULL COMMENT '核定工时（小时）',
  ADD COLUMN hours_locked TINYINT(1) DEFAULT 0 COMMENT '工时是否已锁定：0=未锁定 1=已锁定',
  ADD COLUMN is_published TINYINT(1) DEFAULT 0 COMMENT '是否发布到工单池：0=否 1=是',
  ADD COLUMN grab_user_id INT DEFAULT NULL COMMENT '抢单人ID',
  ADD COLUMN grab_user_name VARCHAR(100) DEFAULT NULL COMMENT '抢单人姓名',
  ADD COLUMN grab_time DATETIME DEFAULT NULL COMMENT '抢单时间';
```

### 2. work_report（报工申请表）

| 字段 | 类型 | 注释 |
|------|------|------|
| id | INT, PK, AUTO | 主键 |
| wo_id | INT, NOT NULL | 关联工单ID |
| reporter_id | INT, NOT NULL | 报工人ID |
| reporter_name | VARCHAR(100) | 报工人姓名 |
| actual_hours | DECIMAL(10,2) | 实际工时 |
| completed_qty | INT, DEFAULT 0 | 完工数量 |
| report_content | TEXT | 报工说明 |
| status | INT, DEFAULT 0 | 状态：0=待审核 1=已通过 2=已拒绝 |
| report_time | DATETIME | 报工时间 |
| review_time | DATETIME | 审核时间 |
| reviewer_id | INT | 审核人ID |
| reviewer_name | VARCHAR(100) | 审核人姓名 |
| reject_reason | TEXT | 拒绝原因 |
| create_time | DATETIME | 创建时间 |

### 3. 状态枚举说明

**工单状态（现有 WorkOrder.status）扩展：**

| 值 | 名称 | 说明 |
|----|------|------|
| 1 | 待发布 | 草稿状态 |
| 2 | 已发布/待抢 | 工单池可见 |
| 3 | 已抢单/进行中 | 有人抢单后 |
| 4 | 报工待审 | 提交了报工，等待审核 |
| 5 | 审核拒绝 | 报工被拒，恢复进行中 |
| 6 | 已完成 | 审核通过，标记完成 |

**报工状态（work_report.status）：**

| 值 | 名称 |
|----|------|
| 0 | 待审核 |
| 1 | 已通过 |
| 2 | 已拒绝 |

## 二、核心业务流程

```
创建工单 → 设置核定工时 + hours_locked=1
    ↓
发布工单 → is_published=1, status=2（工单池可见）
    ↓
员工抢单 → grab_user_id=当前用户, status=3
    ↓
员工完工提交报工 → work_report记录, status=4
    ↓
质检审核 → work_report.status=1, WorkOrder.status=6（自动完成）
    ↓（如果拒绝）→ WorkOrder.status=5（可重新报工）
```

## 三、API 设计

### 3.1 发布工单到工单池

```
POST /api/grab/publish
Body: { wo_id: int, estimated_hours: float }
Response: { message, wo_code, estimated_hours }
```

### 3.2 工单池列表（可抢工单）

```
GET /api/grab/pool?page=1&page_size=20&device_type=xxx
Response: { list: [{wo_code, device_type, estimated_hours, quantity, ...}], pagination }
```

### 3.3 抢单

```
POST /api/grab/grab
Body: { wo_id: int }
Response: { message, grab_time }
```

### 3.4 提交报工申请

```
POST /api/grab/report
Body: { wo_id: int, actual_hours: float, completed_qty: int, report_content: str }
Response: { message, report_id }
```

### 3.5 我的报工（报工人视角）

```
GET /api/grab/my-reports?status=0&page=1&page_size=20
Response: { list, pagination }
```

### 3.6 报工审核列表（质检角色）

```
GET /api/grab/pending-reviews?page=1&page_size=20
Response: { list, pagination }
```

### 3.7 审核报工

```
POST /api/grab/review
Body: { report_id: int, action: "approve"|"reject", comment: str }
Response: { message }
```

## 四、实现计划

### Phase 1: 数据库层（2个文件）

1. **`app/models/grab_order.py`** — 新建，包含：
   - `GrabWorkOrder` — 扩展现有 WorkOrder 的抢单相关字段（不在原表改，通过关联查询）
   - `WorkReport` — 报工申请
   - `WorkReportApproval` — 报工审核记录

2. **`backend/create_grab_order_tables.py`** — 建表脚本

### Phase 2: Schema 层

3. **`app/schemas/grab_order.py`** — 新建，Pydantic schemas

### Phase 3: API 层

4. **`app/api/grab_order.py`** — 新建，核心 API 实现

### Phase 4: 注册路由

5. **`app/api/__init__.py`** 或 `app/main.py` — 注册新路由

### Phase 5: 前端（可选，渐进式）

6. 工单池页面 `src/views/grab-order/Pool.vue`
7. 报工申请页面 `src/views/grab-order/Report.vue`
8. 报工审核页面 `src/views/grab-order/Review.vue`

## 五、风险与依赖

- **现有 WorkOrder.status 枚举**：需确认现有代码中 status=1~6 的使用情况，本方案复用现有 status 字段，不新增表
- **权限控制**：抢单/报工需要工人角色，审核需要质检角色（通过 `require_roles` 控制）
- **工时锁定逻辑**：在发布 API 中一次性写入 estimated_hours 并锁定，后续 API 禁止修改该字段
- **并发抢单**：使用事务 + SELECT FOR UPDATE 防止并发抢单

## 六、预估工作量

| Phase | 内容 | 复杂度 |
|-------|------|--------|
| Phase 1 | Model + 建表脚本 | Low |
| Phase 2 | Schema 定义 | Low |
| Phase 3 | API 实现（6个端点） | Medium |
| Phase 4 | 路由注册 | Low |
| Phase 5 | 前端页面（可选） | Medium |

预计后端核心实现：**约 300-400 行代码**，不含前端。