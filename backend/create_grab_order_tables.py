"""
抢单工单管理 - 数据库迁移脚本
运行方式: python create_grab_order_tables.py
"""
import pymysql
import os
from dotenv import load_dotenv

load_dotenv()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "feifan")

conn = pymysql.connect(host=DB_HOST, port=DB_PORT, user=DB_USER, password=DB_PASSWORD, database=DB_NAME, charset="utf8mb4")
cursor = conn.cursor()

# ============================================================
# 1. 扩展 work_order 表（6个字段）
# ============================================================
print(">>> 扩展 work_order 表...")
alter_wo_sql = """
ALTER TABLE work_order
  ADD COLUMN estimated_hours DECIMAL(10,2) DEFAULT NULL COMMENT '核定工时（小时）',
  ADD COLUMN hours_locked TINYINT(1) DEFAULT 0 COMMENT '工时是否已锁定：0=未锁定 1=已锁定',
  ADD COLUMN is_published TINYINT(1) DEFAULT 0 COMMENT '是否发布到工单池：0=否 1=是',
  ADD COLUMN grab_user_id INT DEFAULT NULL COMMENT '抢单人ID',
  ADD COLUMN grab_user_name VARCHAR(100) DEFAULT NULL COMMENT '抢单人姓名',
  ADD COLUMN grab_time DATETIME DEFAULT NULL COMMENT '抢单时间';
"""
try:
    cursor.execute(alter_wo_sql)
    conn.commit()
    print("  work_order 扩展字段成功")
except pymysql.err.OperationalError as e:
    if "Duplicate column" in str(e):
        print("  work_order 扩展字段已存在，跳过")
    else:
        raise

# ============================================================
# 2. work_report（报工申请表）
# ============================================================
print(">>> 创建 work_report 表...")
create_wr_sql = """
CREATE TABLE IF NOT EXISTS work_report (
  id              INT AUTO_INCREMENT PRIMARY KEY,
  wo_id           INT            NOT NULL COMMENT '关联工单ID',
  reporter_id     INT            NOT NULL COMMENT '报工人ID',
  reporter_name   VARCHAR(100)   DEFAULT NULL COMMENT '报工人姓名',
  actual_hours    DECIMAL(10,2)  DEFAULT NULL COMMENT '实际工时（小时）',
  completed_qty   INT            DEFAULT 0 COMMENT '完工数量',
  report_content  TEXT           DEFAULT NULL COMMENT '报工说明',
  status          TINYINT        DEFAULT 0 COMMENT '状态：0=待审核 1=已通过 2=已拒绝',
  report_time     DATETIME       DEFAULT NULL COMMENT '报工时间',
  review_time     DATETIME       DEFAULT NULL COMMENT '审核时间',
  reviewer_id     INT            DEFAULT NULL COMMENT '审核人ID',
  reviewer_name   VARCHAR(100)   DEFAULT NULL COMMENT '审核人姓名',
  reject_reason   TEXT           DEFAULT NULL COMMENT '拒绝原因',
  create_time     DATETIME       DEFAULT CURRENT_TIMESTAMP,
  update_time     DATETIME       DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_wo_id   (wo_id),
  INDEX idx_reporter (reporter_id),
  INDEX idx_status   (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='报工申请表';
"""
try:
    cursor.execute(create_wr_sql)
    conn.commit()
    print("  work_report 创建成功")
except Exception as e:
    print(f"  work_report 错误: {e}")

# ============================================================
# 3. work_report_approval（报工审核记录）
# ============================================================
print(">>> 创建 work_report_approval 表...")
create_wra_sql = """
CREATE TABLE IF NOT EXISTS work_report_approval (
  id            INT AUTO_INCREMENT PRIMARY KEY,
  report_id     INT            NOT NULL COMMENT '关联报工ID',
  step          INT            DEFAULT 1 COMMENT '审批步骤',
  approver_id   INT            NOT NULL COMMENT '审批人ID',
  approver_name VARCHAR(100)   DEFAULT NULL COMMENT '审批人姓名',
  action        VARCHAR(20)     NOT NULL COMMENT '操作：approve/reject',
  comment       TEXT           DEFAULT NULL COMMENT '审批意见',
  create_time   DATETIME       DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_report_id (report_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='报工审核记录表';
"""
try:
    cursor.execute(create_wra_sql)
    conn.commit()
    print("  work_report_approval 创建成功")
except Exception as e:
    print(f"  work_report_approval 错误: {e}")

cursor.close()
conn.close()
print("\n完成！")