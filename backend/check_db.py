#!/usr/bin/env python
"""
数据库诊断脚本 - 检查角色表结构
"""
import sys
sys.path.insert(0, '.')

from app.database import engine
from sqlalchemy import text

def check_database():
    print("=" * 50)
    print("数据库诊断")
    print("=" * 50)

    with engine.connect() as conn:
        # 检查 role 表结构
        print("\n[1] 检查 role 表结构:")
        try:
            result = conn.execute(text("DESC role"))
            print("  字段名          | 类型         | 可空 | 键")
            print("  " + "-" * 50)
            for row in result:
                print(f"  {str(row[0]):14} | {str(row[1]):12} | {str(row[2]):4} | {str(row[3])}")
        except Exception as e:
            print(f"  [错误] {e}")

        # 检查 operation_log 表是否存在
        print("\n[2] 检查 operation_log 表:")
        try:
            result = conn.execute(text("DESC operation_log"))
            print("  表存在 ✓")
        except Exception as e:
            print(f"  [错误] 表不存在或无法访问: {e}")

        # 检查现有角色数据
        print("\n[3] 现有角色数据:")
        try:
            result = conn.execute(text("SELECT id, role_code, role_name, role_type FROM role"))
            print("  ID | 角色代码 | 角色名称 | 类型")
            print("  " + "-" * 40)
            for row in result:
                print(f"  {row[0]} | {row[1]:8} | {row[2]:8} | {row[3]}")
        except Exception as e:
            print(f"  [错误] {e}")

        # 检查 user 表结构
        print("\n[4] 检查 user 表结构 (role_id 字段):")
        try:
            result = conn.execute(text("DESC user"))
            for row in result:
                if 'role' in row[0].lower():
                    print(f"  {row[0]} | {row[1]} | 可空: {row[2]}")
        except Exception as e:
            print(f"  [错误] {e}")

    print("\n" + "=" * 50)
    print("诊断完成")
    print("=" * 50)

if __name__ == "__main__":
    check_database()
