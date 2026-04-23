"""
初始化绩效模块数据库表
使用 SQLAlchemy 自动创建表
"""
from app.database import engine, Base
from app.models.performance import ProcessPrice, PerformanceRecord
from sqlalchemy.orm import Session


def init_performance_tables():
    """创建绩效模块的数据表"""
    # 导入所有模型以确保它们被注册到 Base
    from app.models.user import User, Role
    from app.models.work_order import WorkOrder, WorkOrderProcess
    from app.models.work_record import WorkRecord
    from app.models.part import NonStdPart, Inventory, InventoryTransaction

    print("创建绩效模块数据表...")
    Base.metadata.create_all(bind=engine)
    print("完成!")

    # 初始化默认工价数据
    with Session(engine) as session:
        existing = session.query(ProcessPrice).count()
        if existing == 0:
            default_prices = [
                ProcessPrice(process_name='设计', unit='批次', unit_price=50.00, description='设计环节按批次计费'),
                ProcessPrice(process_name='采购', unit='批次', unit_price=30.00, description='采购环节按批次计费'),
                ProcessPrice(process_name='加工', unit='件', unit_price=5.00, description='加工环节按件数计费'),
                ProcessPrice(process_name='组装', unit='件', unit_price=8.00, description='组装环节按件数计费'),
                ProcessPrice(process_name='初调', unit='小时', unit_price=20.00, description='初调环节按工时计费'),
                ProcessPrice(process_name='老化', unit='小时', unit_price=15.00, description='老化环节按工时计费'),
                ProcessPrice(process_name='精调', unit='小时', unit_price=25.00, description='精调环节按工时计费'),
                ProcessPrice(process_name='校验', unit='件', unit_price=10.00, description='校验环节按件数计费'),
                ProcessPrice(process_name='出厂', unit='批次', unit_price=20.00, description='出厂环节按批次计费'),
            ]
            session.add_all(default_prices)
            session.commit()
            print(f"已初始化 {len(default_prices)} 条工序工价数据")
        else:
            print(f"工序工价已存在 ({existing} 条)，跳过初始化")


if __name__ == "__main__":
    init_performance_tables()
