# Models module - import all models to ensure proper SQLAlchemy relationship resolution
from app.models.user import User, Role
from app.models.dict import SysDict, SysDictType
from app.models.calibration_certificate import CalibrationCertificate
from app.models.custom_demand import CustomDemand
from app.models.work_order import WorkOrder, WorkOrderProcess, WorkOrderItem, WorkOrderItemProcess
from app.models.process_template import ProcessTemplate, ProcessTemplateStep
from app.models.part import NonStdPart, Inventory, InventoryTransaction
from app.models.debug_record import DebugRecord, DebugTemplate
from app.models.work_record import WorkRecord
from app.models.trace import DeviceTrace
from app.models.operation_log import OperationLog
from app.models.exception_report import ExceptionReport
from app.models.notification import Notification
from app.models.approval import ApprovalFlow, ApprovalTask, ApprovalRecord
from app.models.quality import QualityInspection, QualityInspectionItem, QualityStandard
from app.models.kit_check import KitCheck
from app.models.production_exception import ProductionException
from app.models.design_file import DesignFile
from app.models.purchase import PurchaseOrder, PurchaseOrderItem, Supplier
from app.models.piece_rate import PieceRateConfig, PieceRateRecord
from app.models.equipment import Equipment, EquipmentCheck, EquipmentMaintenance
from app.models.bom import ProductBom, ProductBomItem
from app.models.print_template import PrintTemplate, PrintRecord
from app.models.performance import ProcessPrice, PerformanceRecord
