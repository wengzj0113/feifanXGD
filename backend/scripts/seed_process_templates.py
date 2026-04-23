"""
工序模板种子数据
适用于：广州市徐力电子科技有限公司（锂电池后段非标设备）
运行方式: python scripts/seed_process_templates.py
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.process_template import ProcessTemplate, ProcessTemplateStep
from app.config import settings
from dotenv import load_dotenv

load_dotenv()

engine = create_engine(settings.DATABASE_URL, echo=False)
Session = sessionmaker(bind=engine)
db = Session()

# ----------------------------------------------------------
# 工序模板定义
# ----------------------------------------------------------

TEMPLATES = [
    # ========== 模板A：简单版（全局默认）==========
    {
        "name": "简单版（通用）",
        "product_model": "__DEFAULT__",
        "device_type": None,
        "description": "适用于小批量、成熟机型的快速工单，5步精简流程",
        "is_default": True,
        "steps": [
            {"process_name": "方案设计",       "is_required": True,  "default_duration_hours": 8,   "description": "技术方案、出图"},
            {"process_name": "采购齐料",       "is_required": True,  "default_duration_hours": 48,  "description": "物料采购、入库"},
            {"process_name": "整机组装",       "is_required": True,  "default_duration_hours": 24,  "description": "机械装配、电气接线"},
            {"process_name": "电气调试",       "is_required": True,  "default_duration_hours": 16,  "description": "电气、软件联调"},
            {"process_name": "出厂检验",       "is_required": True,  "default_duration_hours": 8,   "description": "QC终检、试运行"},
        ]
    },
    # ========== 模板B：标准版（通用）==========
    {
        "name": "标准版（通用）",
        "product_model": "STANDARD-GENERAL",
        "device_type": None,
        "description": "适用于常规非标设备，13步完整流程（主力模板）",
        "is_default": False,
        "steps": [
            {"process_name": "需求分析",       "is_required": True,  "default_duration_hours": 8,   "description": "客户需求确认、技术对接"},
            {"process_name": "方案设计",       "is_required": True,  "default_duration_hours": 16,  "description": "总体方案、技术路线"},
            {"process_name": "详细设计",       "is_required": True,  "default_duration_hours": 24,  "description": "工程图纸、BOM清单"},
            {"process_name": "采购齐料",       "is_required": True,  "default_duration_hours": 72,  "description": "物料采购、仓库齐料"},
            {"process_name": "部件加工",       "is_required": True,  "default_duration_hours": 48,  "description": "非标件加工、表面处理"},
            {"process_name": "整机组装",       "is_required": True,  "default_duration_hours": 32,  "description": "机械装配、电气安装"},
            {"process_name": "机械调试",       "is_required": True,  "default_duration_hours": 16,  "description": "机械精度、运动测试"},
            {"process_name": "电气调试",       "is_required": True,  "default_duration_hours": 16,  "description": "电气接线、PLC调试"},
            {"process_name": "软件调试",       "is_required": True,  "default_duration_hours": 16,  "description": "上位机、通讯调试"},
            {"process_name": "老化测试",       "is_required": False, "default_duration_hours": 72,  "description": "72h连续运行测试（可选）"},
            {"process_name": "参数整定",       "is_required": True,  "default_duration_hours": 8,   "description": "工艺参数优化"},
            {"process_name": "精度校验",       "is_required": True,  "default_duration_hours": 8,   "description": "测量精度校准"},
            {"process_name": "出厂检验",       "is_required": True,  "default_duration_hours": 8,   "description": "QC检验、出厂报告"},
        ]
    },
    # ========== 模板C：详细版（大型/首台套设备）==========
    {
        "name": "详细版（大型设备）",
        "product_model": "DETAILED-LARGE",
        "device_type": None,
        "description": "适用于大型/复杂/首台套设备，19步超详细流程",
        "is_default": False,
        "steps": [
            {"process_name": "需求确认",       "is_required": True,  "default_duration_hours": 8,   "description": "技术协议、方案评审"},
            {"process_name": "方案评审",       "is_required": True,  "default_duration_hours": 8,   "description": "内部方案评审、客户确认"},
            {"process_name": "详细设计",       "is_required": True,  "default_duration_hours": 48,  "description": "全部工程图纸、三维建模"},
            {"process_name": "设计评审",       "is_required": True,  "default_duration_hours": 8,   "description": "DFMEA、设计验证"},
            {"process_name": "采购齐料",       "is_required": True,  "default_duration_hours": 96,  "description": "长周期物料采购、齐料清点"},
            {"process_name": "部件加工",       "is_required": True,  "default_duration_hours": 72,  "description": "大型结构件加工、装配"},
            {"process_name": "机械装配",       "is_required": True,  "default_duration_hours": 48,  "description": "总装、精度调整"},
            {"process_name": "机械调试",       "is_required": True,  "default_duration_hours": 24,  "description": "机械性能测试"},
            {"process_name": "电气装配",       "is_required": True,  "default_duration_hours": 24,  "description": "电气柜装配、电缆敷设"},
            {"process_name": "电气调试",       "is_required": True,  "default_duration_hours": 24,  "description": "PLC程序、变频器调试"},
            {"process_name": "软件调试",       "is_required": True,  "default_duration_hours": 24,  "description": "上位机软件、数据库配置"},
            {"process_name": "老化测试",       "is_required": False, "default_duration_hours": 120, "description": "120h连续运行测试（可选）"},
            {"process_name": "整机联调",       "is_required": True,  "default_duration_hours": 32,  "description": "机电软联合调试"},
            {"process_name": "参数整定",       "is_required": True,  "default_duration_hours": 16,  "description": "工艺参数优化确认"},
            {"process_name": "精度校验",       "is_required": True,  "default_duration_hours": 8,   "description": "测量系统校准"},
            {"process_name": "OCV/DCIR检测",  "is_required": True,  "default_duration_hours": 16,  "description": "开路电压、内阻测试验证"},
            {"process_name": "品质终检",       "is_required": True,  "default_duration_hours": 8,   "description": "QC全面检验"},
            {"process_name": "试运行",         "is_required": True,  "default_duration_hours": 24,  "description": "模拟生产运行"},
            {"process_name": "终验收",         "is_required": True,  "default_duration_hours": 8,   "description": "客户终验、签字确认"},
        ]
    },
    # ========== 模板D：落地执行版（现场安装调试）==========
    {
        "name": "落地执行版（现场安装调试）",
        "product_model": "ONSITE-EXECUTION",
        "device_type": None,
        "description": "适用于设备到客户端现场安装、调试、验收",
        "is_default": False,
        "steps": [
            {"process_name": "现场准备",       "is_required": True,  "default_duration_hours": 8,   "description": "场地、基础就位确认"},
            {"process_name": "设备就位",       "is_required": True,  "default_duration_hours": 8,   "description": "设备搬运、定位固定"},
            {"process_name": "电气接线",       "is_required": True,  "default_duration_hours": 16,  "description": "主电缆、控制柜接线"},
            {"process_name": "气路/管路连接",  "is_required": True,  "default_duration_hours": 12,  "description": "气管、水管、冷却管路"},
            {"process_name": "设备上电",       "is_required": True,  "default_duration_hours": 4,   "description": "安全检查、初次上电"},
            {"process_name": "机械调试",       "is_required": True,  "default_duration_hours": 16,  "description": "机械原点、回零调试"},
            {"process_name": "电气调试",       "is_required": True,  "default_duration_hours": 16,  "description": "电气信号、PLC联调"},
            {"process_name": "软件调试",       "is_required": True,  "default_duration_hours": 16,  "description": "上位机、通讯网络配置"},
            {"process_name": "OCV检测",       "is_required": True,  "default_duration_hours": 8,   "description": "开路电压采集验证"},
            {"process_name": "气密性检测",     "is_required": True,  "default_duration_hours": 8,   "description": "气路密封性测试"},
            {"process_name": "参数验证",       "is_required": True,  "default_duration_hours": 8,   "description": "工艺参数确认、写入"},
            {"process_name": "老化运行",       "is_required": False, "default_duration_hours": 48,  "description": "带料老化运行（可选）"},
            {"process_name": "客户验收签字",   "is_required": True,  "default_duration_hours": 4,   "description": "客户终验收、签字"},
            {"process_name": "资料移交",       "is_required": True,  "default_duration_hours": 8,   "description": "图纸、说明书、合格证移交"},
        ]
    },
    # ========== 模板E：化成/分容设备专用 ==========
    {
        "name": "标准版（化成/分容设备）",
        "product_model": "STANDARD-FORMATION",
        "device_type": "pressure_formation",
        "description": "适用于压力化成分容设备，13步完整流程",
        "is_default": False,
        "steps": [
            {"process_name": "方案设计",       "is_required": True,  "default_duration_hours": 16,  "description": "化成工艺方案设计"},
            {"process_name": "采购齐料",       "is_required": True,  "default_duration_hours": 72,  "description": "专用夹具、气缸采购"},
            {"process_name": "结构件加工",     "is_required": True,  "default_duration_hours": 48,  "description": "压力腔体、框架加工"},
            {"process_name": "整机组装",       "is_required": True,  "default_duration_hours": 32,  "description": "机械装配、压力机构安装"},
            {"process_name": "压力机构调试",   "is_required": True,  "default_duration_hours": 24,  "description": "压力标定、行程调试"},
            {"process_name": "电气调试",       "is_required": True,  "default_duration_hours": 24,  "description": "PLC、变频器、充放电模块"},
            {"process_name": "温控系统调试",   "is_required": True,  "default_duration_hours": 16,  "description": "温控精度±1°C验证"},
            {"process_name": "气密性检测",     "is_required": True,  "default_duration_hours": 8,   "description": "压力腔气密性测试"},
            {"process_name": "充放电测试",     "is_required": True,  "default_duration_hours": 48,  "description": "小批量电芯化成测试"},
            {"process_name": "精度校验",       "is_required": True,  "default_duration_hours": 8,   "description": "电压、电流精度校准"},
            {"process_name": "老化测试",       "is_required": False, "default_duration_hours": 72,  "description": "连续充放电老化测试"},
            {"process_name": "品质终检",       "is_required": True,  "default_duration_hours": 8,   "description": "QC全面检验"},
            {"process_name": "出厂检验",       "is_required": True,  "default_duration_hours": 8,   "description": "出厂检验报告"},
        ]
    },
    # ========== 模板F：OCV检测设备专用 ==========
    {
        "name": "标准版（OCV检测设备）",
        "product_model": "STANDARD-OCV",
        "device_type": "ocv_tester",
        "description": "适用于OCV开路电压检测设备，12步完整流程",
        "is_default": False,
        "steps": [
            {"process_name": "方案设计",       "is_required": True,  "default_duration_hours": 12,  "description": "OCV检测方案设计"},
            {"process_name": "采购齐料",       "is_required": True,  "default_duration_hours": 48,  "description": "探针、治具采购"},
            {"process_name": "机械装配",       "is_required": True,  "default_duration_hours": 24,  "description": "输送机构、探针塔安装"},
            {"process_name": "电气装配",       "is_required": True,  "default_duration_hours": 16,  "description": "控制柜、电缆、传感器"},
            {"process_name": "探针治具调试",   "is_required": True,  "default_duration_hours": 16,  "description": "探针对位、压力调试"},
            {"process_name": "电气调试",       "is_required": True,  "default_duration_hours": 16,  "description": "PLC、运动控制调试"},
            {"process_name": "软件调试",       "is_required": True,  "default_duration_hours": 16,  "description": "上位机、数据采集配置"},
            {"process_name": "OCV精度校准",   "is_required": True,  "default_duration_hours": 12,  "description": "电压采集精度校准（±1mV）"},
            {"process_name": "内阻测试验证",   "is_required": True,  "default_duration_hours": 8,   "description": "ACIR/DCIR测试验证"},
            {"process_name": "老化测试",       "is_required": False, "default_duration_hours": 48,  "description": "连续运行稳定性测试"},
            {"process_name": "品质终检",       "is_required": True,  "default_duration_hours": 8,   "description": "QC全面检验"},
            {"process_name": "出厂检验",       "is_required": True,  "default_duration_hours": 8,   "description": "出厂检验报告"},
        ]
    },
]


def seed():
    print("=" * 60)
    print("开始插入工序模板数据...")
    print("=" * 60)

    created = 0
    skipped = 0

    for tpl_data in TEMPLATES:
        steps_data = tpl_data.pop("steps")

        # 检查是否已存在（按 product_model 判断）
        existing = db.query(ProcessTemplate).filter(
            ProcessTemplate.product_model == tpl_data["product_model"]
        ).first()

        if existing:
            print(f"  跳过（已存在）: {tpl_data['name']} ({tpl_data['product_model']})")
            skipped += 1
            continue

        # 如果设为默认，先取消其他默认
        if tpl_data.get("is_default"):
            db.query(ProcessTemplate).filter(
                ProcessTemplate.is_default == 1
            ).update({"is_default": 0})

        tpl = ProcessTemplate(
            name=tpl_data["name"],
            product_model=tpl_data["product_model"],
            device_type=tpl_data.get("device_type"),
            description=tpl_data.get("description"),
            is_default=1 if tpl_data.get("is_default") else 0,
            status=1,
            creator_id=1,
        )
        db.add(tpl)
        db.flush()

        for i, step in enumerate(steps_data, 1):
            s = ProcessTemplateStep(
                template_id=tpl.id,
                process_name=step["process_name"],
                process_order=i,
                is_required=1 if step.get("is_required", True) else 0,
                default_duration_hours=step.get("default_duration_hours"),
                quality_check_required=0,
                description=step.get("description"),
            )
            db.add(s)

        db.commit()
        print(f"  创建: {tpl.name} | 型号={tpl.product_model} | 类型={tpl.device_type or '通用'} | 工序={len(steps_data)}步")
        created += 1

    print("=" * 60)
    print(f"完成！新建={created}，跳过（已存在）={skipped}，总计={created + skipped} 个模板")
    print("=" * 60)


if __name__ == "__main__":
    try:
        seed()
    except Exception as e:
        db.rollback()
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()
