#!/usr/bin/env python
"""
创建数据库并初始化
"""
import sys
sys.path.insert(0, '.')

import pymysql

# 连接 MySQL 服务器（不指定数据库）
conn = pymysql.connect(
    host='localhost',
    user='root',
    password='123',
    charset='utf8mb4'
)

cursor = conn.cursor()

# 创建数据库
print("创建数据库 feifanxgd...")
cursor.execute("CREATE DATABASE IF NOT EXISTS feifanxgd CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
print("✓ 数据库创建成功")

conn.close()

# 现在连接数据库并创建表
from app.database import engine, Base

print("\n初始化数据库表...")
Base.metadata.create_all(bind=engine)
print("✓ 表创建成功")

# 导入并运行初始化数据
import init_db
print("\n初始化默认数据...")
init_db.init_database()
print("✓ 默认数据创建成功")

print("\n" + "=" * 50)
print("数据库初始化完成！")
print("=" * 50)
print("\n可以启动后端服务并测试角色创建了。")
