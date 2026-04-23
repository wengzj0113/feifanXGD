// Mock API responses for testing

export const mockLoginResponse = {
  code: 200,
  message: 'success',
  data: {
    token: 'mock-access-token-12345',
    refresh_token: 'mock-refresh-token-67890',
    expires_in: 7200,
    user_info: {
      id: 1,
      username: 'admin',
      real_name: '管理员',
      phone: '13800138000',
      role_id: 1,
      role_name: '管理员',
      role_code: 'admin',
      department: '生产部'
    }
  }
}

export const mockUserInfo = {
  id: 1,
  username: 'admin',
  real_name: '管理员',
  phone: '13800138000',
  role_id: 1,
  role_name: '管理员',
  role_code: 'admin',
  department: '生产部',
  permissions: ['*']
}

export const mockCustomDemandList = {
  list: [
    {
      id: 1,
      demand_code: 'CD20260412001',
      customer_name: '宁德时代',
      device_type: 'formation_cycling',
      device_type_name: '化成分容设备',
      delivery_time: '2026-05-01',
      status: 0,
      status_name: '待设计',
      create_time: '2026-04-12T10:00:00'
    },
    {
      id: 2,
      demand_code: 'CD20260412002',
      customer_name: '比亚迪',
      device_type: 'testing',
      device_type_name: '检测设备',
      delivery_time: '2026-05-15',
      status: 1,
      status_name: '设计完成',
      create_time: '2026-04-12T11:00:00'
    },
    {
      id: 3,
      demand_code: 'CD20260412003',
      customer_name: '中创新航',
      device_type: 'formation_cycling',
      device_type_name: '化成分容设备',
      delivery_time: '2026-06-01',
      status: 2,
      status_name: '已下单',
      create_time: '2026-04-12T12:00:00'
    }
  ],
  pagination: {
    page: 1,
    page_size: 20,
    total: 3,
    total_pages: 1
  }
}

export const mockCustomDemandDetail = {
  id: 1,
  demand_code: 'CD20260412001',
  customer_name: '宁德时代',
  device_type: 'formation_cycling',
  device_type_name: '化成分容设备',
  spec_param: {
    voltage_range: '0-5V',
    current_range: '0-100A',
    channels: 8
  },
  design_require: '化成分容设备，需支持多通道同时测试',
  delivery_time: '2026-05-01',
  status: 0,
  status_name: '待设计',
  design_file: null,
  create_user: 1,
  create_user_name: '管理员',
  create_time: '2026-04-12T10:00:00',
  work_orders: []
}

export const mockWorkOrderList = {
  list: [
    {
      id: 1,
      wo_code: 'WO20260412001',
      device_serial: 'SN20260412001',
      device_type: 'formation_cycling',
      status: 0,
      status_name: '待设计',
      priority: 1,
      priority_name: '低',
      create_time: '2026-04-12T10:00:00'
    },
    {
      id: 2,
      wo_code: 'WO20260412002',
      device_serial: 'SN20260412002',
      device_type: 'testing',
      status: 2,
      status_name: '已下发',
      priority: 3,
      priority_name: '高',
      create_time: '2026-04-12T11:00:00'
    }
  ],
  pagination: {
    page: 1,
    page_size: 20,
    total: 2,
    total_pages: 1
  }
}

export const mockWorkOrderDetail = {
  id: 1,
  wo_code: 'WO20260412001',
  demand_id: 1,
  device_type: 'formation_cycling',
  device_serial: 'SN20260412001',
  plan_qty: 1,
  start_time: '2026-04-15',
  end_time: '2026-05-01',
  actual_start_time: null,
  actual_end_time: null,
  status: 0,
  status_name: '待设计',
  priority: 1,
  priority_name: '低',
  remark: '测试工单',
  create_user: 1,
  create_user_name: '管理员',
  create_time: '2026-04-12T10:00:00',
  customer_name: '宁德时代',
  processes: [
    { id: 1, process_code: 'DES001', process_name: '设计建模', sort: 1, status: 0, status_name: '未开始' },
    { id: 2, process_code: 'PUR001', process_name: '部件采购', sort: 2, status: 0, status_name: '未开始' },
    { id: 3, process_code: 'ASM001', process_name: '整机组装', sort: 3, status: 0, status_name: '未开始' }
  ],
  debug_records: []
}

export const mockPartList = {
  list: [
    {
      id: 1,
      part_code: 'PART20260412001',
      part_name: '电芯夹具',
      part_type: 'self_made',
      spec: '标准型',
      unit: '套',
      supplier: '内部加工',
      stock_qty: 10,
      safe_stock: 5,
      status: 1
    },
    {
      id: 2,
      part_code: 'PART20260412002',
      part_name: '温度传感器',
      part_type: 'purchased',
      spec: 'K型',
      unit: '个',
      supplier: '某某供应商',
      stock_qty: 3,
      safe_stock: 5,
      status: 1
    }
  ],
  pagination: {
    page: 1,
    page_size: 20,
    total: 2,
    total_pages: 1
  }
}

export const mockDebugList = {
  list: [
    {
      id: 1,
      wo_id: 1,
      device_serial: 'SN20260412001',
      debug_type: 'initial',
      debug_type_name: '初调',
      debug_time: '2026-04-12T14:00:00',
      debug_result: 'pass',
      debug_result_name: '合格',
      debug_problem: null,
      solve_method: null
    },
    {
      id: 2,
      wo_id: 1,
      device_serial: 'SN20260412001',
      debug_type: 'aging',
      debug_type_name: '老化测试',
      debug_time: '2026-04-12T16:00:00',
      debug_result: 'fail',
      debug_result_name: '不合格',
      debug_problem: '温度偏差超标',
      solve_method: '校准传感器'
    }
  ],
  pagination: {
    page: 1,
    page_size: 20,
    total: 2,
    total_pages: 1
  }
}

export const mockProductionReport = {
  summary: {
    total_wo: 10,
    completed_wo: 3,
    in_progress_wo: 7,
    completion_rate: 30.0
  },
  by_status: [
    { status: 0, status_name: '待设计', count: 2 },
    { status: 1, status_name: '设计完成', count: 1 },
    { status: 2, status_name: '已下发', count: 2 },
    { status: 4, status_name: '组装中', count: 2 },
    { status: 6, status_name: '调试合格', count: 3 }
  ],
  by_device_type: [
    { device_type: 'formation_cycling', total: 6, completed: 2 },
    { device_type: 'testing', total: 4, completed: 1 }
  ]
}

export const mockDebugReport = {
  summary: {
    total: 15,
    pass: 12,
    fail: 3,
    pass_rate: 80.0
  },
  by_type: [
    { debug_type: 'initial', debug_type_name: '初调', total: 5, pass: 4, fail: 1, pass_rate: 80.0 },
    { debug_type: 'aging', debug_type_name: '老化测试', total: 4, pass: 3, fail: 1, pass_rate: 75.0 },
    { debug_type: 'fine', debug_type_name: '精调', total: 4, pass: 3, fail: 1, pass_rate: 75.0 },
    { debug_type: 'check', debug_type_name: '校验', total: 2, pass: 2, fail: 0, pass_rate: 100.0 }
  ]
}

// API mock functions
export const createMockApi = (handlers = {}) => {
  return vi.fn((url, data, config) => {
    const path = new URL(url, 'http://localhost').pathname

    // Auth APIs
    if (path.includes('/auth/login')) {
      return handlers.login ? handlers.login(data) : Promise.resolve(mockLoginResponse)
    }
    if (path.includes('/auth/userInfo')) {
      return handlers.userInfo ? handlers.userInfo() : Promise.resolve(mockUserInfo)
    }

    // Custom Demand APIs
    if (path.includes('/customDemand/create')) {
      return handlers.createDemand ? handlers.createDemand(data) : Promise.resolve({ id: 1 })
    }
    if (path.includes('/customDemand/list')) {
      return handlers.listDemands ? handlers.listDemands() : Promise.resolve(mockCustomDemandList)
    }
    if (path.includes('/customDemand/detail')) {
      const id = path.split('/').pop()
      return handlers.getDemandDetail ? handlers.getDemandDetail(id) : Promise.resolve(mockCustomDemandDetail)
    }
    if (path.includes('/customDemand/updateStatus')) {
      return handlers.updateDemandStatus ? handlers.updateDemandStatus(data) : Promise.resolve({ message: 'success' })
    }

    // Work Order APIs
    if (path.includes('/workOrder/create')) {
      return handlers.createWorkOrder ? handlers.createWorkOrder(data) : Promise.resolve({ id: 1 })
    }
    if (path.includes('/workOrder/list')) {
      return handlers.listWorkOrders ? handlers.listWorkOrders() : Promise.resolve(mockWorkOrderList)
    }
    if (path.includes('/workOrder/detail')) {
      const id = path.split('/').pop()
      return handlers.getWorkOrderDetail ? handlers.getWorkOrderDetail(id) : Promise.resolve(mockWorkOrderDetail)
    }
    if (path.includes('/workOrder/issue')) {
      return handlers.issueWorkOrder ? handlers.issueWorkOrder(data) : Promise.resolve({ message: 'success' })
    }
    if (path.includes('/workOrder/scan')) {
      const code = path.split('/').pop()
      return handlers.scanCode ? handlers.scanCode(code) : Promise.resolve(mockWorkOrderDetail)
    }

    // Part APIs
    if (path.includes('/nonStdPart/list')) {
      return handlers.listParts ? handlers.listParts() : Promise.resolve(mockPartList)
    }

    // Debug APIs
    if (path.includes('/debugRecord/list')) {
      return handlers.listDebugRecords ? handlers.listDebugRecords() : Promise.resolve(mockDebugList)
    }

    // Report APIs
    if (path.includes('/report/production')) {
      return handlers.productionReport ? handlers.productionReport() : Promise.resolve(mockProductionReport)
    }
    if (path.includes('/report/debug')) {
      return handlers.debugReport ? handlers.debugReport() : Promise.resolve(mockDebugReport)
    }

    // Default response
    return Promise.resolve({ code: 200, data: {} })
  })
}
