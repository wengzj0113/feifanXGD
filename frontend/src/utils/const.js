// ============================================================
// 广州市徐力电子科技有限公司 - 锂电池后段设备专用字典
// ============================================================

// 设备类型（锂电池设备分类）
export const DEVICE_TYPES = [
  { label: '压力化成分容设备', value: 'pressure_formation' },
  { label: '圆柱化成分容设备', value: 'cylindrical_formation' },
  { label: '储能铝壳化成分容设备', value: 'aluminum_formation' },
  { label: 'OCV检测设备', value: 'ocv_tester' },
  { label: 'DCIR测试设备', value: 'dcir_tester' },
  { label: '气密性检测设备', value: 'leak_tester' },
  { label: '均衡性测试设备', value: 'balancing_tester' },
  { label: '其他设备', value: 'other' }
]

// 工单状态（设备制造项目流程）
export const WORK_ORDER_STATUS = [
  { label: '待设计', value: 0 },
  { label: '设计完成', value: 1 },
  { label: '已下发', value: 2 },
  { label: '采购中', value: 3 },
  { label: '组装中', value: 4 },
  { label: '调试中', value: 5 },
  { label: '调试合格', value: 6 },
  { label: '出厂', value: 7 },
  { label: '已交付', value: 8 }
]

// 工序状态
export const PROCESS_STATUS = [
  { label: '未开始', value: 0 },
  { label: '进行中', value: 1 },
  { label: '已完成', value: 2 },
  { label: '异常', value: 3 }
]

// 生产类型
export const PRODUCTION_TYPES = [
  { label: '项目制造', value: 'project', tip: '按客户项目定制生产，全程项目级追溯' },
  { label: '批量生产', value: 'batch', tip: '按批次生产，按批追溯' }
]

// 单品状态（设备制造单品）
export const ITEM_STATUS = [
  { label: '待装配', value: 0 },
  { label: '装配中', value: 1 },
  { label: '已完成', value: 2 },
  { label: '调试中', value: 3 },
  { label: '合格待出厂', value: 4 }
]

// 调试类型（设备制造调试）
export const DEBUG_TYPES = [
  { label: '机械调试', value: 'mechanical' },
  { label: '电气调试', value: 'electrical' },
  { label: '软件调试', value: 'software' },
  { label: '参数整定', value: 'parameter' },
  { label: '老化测试', value: 'aging' },
  { label: '精度校验', value: 'calibration' },
  { label: '整机联调', value: 'fulltest' },
  { label: '终验收', value: 'acceptance' }
]

// 调试结果
export const DEBUG_RESULTS = [
  { label: '合格', value: 'pass' },
  { label: '不合格', value: 'fail' },
  { label: '待整改', value: 'pending' }
]

// 报工类型
export const REPORT_TYPES = [
  { label: '开工', value: 1 },
  { label: '完工', value: 2 },
  { label: '不良', value: 3 },
  { label: '调试记录', value: 4 }
]

// 优先级
export const PRIORITIES = [
  { label: '低', value: 1 },
  { label: '中', value: 2 },
  { label: '高', value: 3 }
]

// 部件类型（电池设备专用）
export const PART_TYPES = [
  { label: '电池模组', value: 'module' },
  { label: '电芯', value: 'cell' },
  { label: '控制板/PCBA', value: 'pcb' },
  { label: '结构件', value: 'structural' },
  { label: '电气件', value: 'electrical' },
  { label: '气动元件', value: 'pneumatic' },
  { label: '液压元件', value: 'hydraulic' },
  { label: '传感器', value: 'sensor' },
  { label: '标准件', value: 'standard' }
]
