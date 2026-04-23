import { defineStore } from 'pinia'
import request from '@/api/request'

export const useDictStore = defineStore('dict', {
  state: () => ({
    // 设备类型（锂电池设备）
    deviceTypeMap: {
      pressure_formation: '压力化成分容设备',
      cylindrical_formation: '圆柱化成分容设备',
      aluminum_formation: '储能铝壳化成分容设备',
      ocv_tester: 'OCV检测设备',
      dcir_tester: 'DCIR测试设备',
      leak_tester: '气密性检测设备',
      balancing_tester: '均衡性测试设备',
      other: '其他设备'
    },
    // 工单状态（设备制造项目流程）
    workOrderStatusMap: {
      0: { name: '待设计', type: 'info' },
      1: { name: '设计完成', type: 'success' },
      2: { name: '已下发', type: 'primary' },
      3: { name: '采购中', type: 'warning' },
      4: { name: '组装中', type: 'primary' },
      5: { name: '调试中', type: 'warning' },
      6: { name: '调试合格', type: 'success' },
      7: { name: '出厂', type: 'success' },
      8: { name: '已交付', type: 'success' }
    },
    processStatusMap: {
      0: { name: '未开始', type: 'info' },
      1: { name: '进行中', type: 'warning' },
      2: { name: '已完成', type: 'success' },
      3: { name: '异常', type: 'danger' }
    },
    // 调试类型（设备制造调试）
    debugTypeMap: {
      mechanical: '机械调试',
      electrical: '电气调试',
      software: '软件调试',
      parameter: '参数整定',
      aging: '老化测试',
      calibration: '精度校验',
      fulltest: '整机联调',
      acceptance: '终验收'
    },
    debugResultMap: {
      pass: { name: '合格', type: 'success' },
      fail: { name: '不合格', type: 'danger' },
      pending: { name: '待整改', type: 'warning' }
    },
    // 部件类型（电池设备专用）
    partTypeMap: {
      module: '电池模组',
      cell: '电芯',
      pcb: '控制板/PCBA',
      structural: '结构件',
      electrical: '电气件',
      pneumatic: '气动元件',
      hydraulic: '液压元件',
      sensor: '传感器',
      standard: '标准件'
    },
    reportTypeMap: {
      1: '开工',
      2: '完工',
      3: '不良',
      4: '调试记录'
    }
  }),

  getters: {
    getDeviceTypeName: (state) => (type) => state.deviceTypeMap[type] || type,
    getWorkOrderStatusName: (state) => (status) => state.workOrderStatusMap[status]?.name || '未知',
    getWorkOrderStatusType: (state) => (status) => state.workOrderStatusMap[status]?.type || 'info',
    getProcessStatusName: (state) => (status) => state.processStatusMap[status]?.name || '未知',
    getDebugTypeName: (state) => (type) => state.debugTypeMap[type] || type,
    getDebugResultName: (state) => (result) => state.debugResultMap[result]?.name || '未知',
    getDebugResultType: (state) => (result) => state.debugResultMap[result]?.type || 'info',
    getPartTypeName: (state) => (type) => state.partTypeMap[type] || type
  }
})
