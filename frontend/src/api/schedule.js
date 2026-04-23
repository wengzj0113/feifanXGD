import request from './request'

export const scheduleApi = {
  // 排程工单列表
  list(params) {
    return request.get('/schedule/list', { params })
  },

  // 自动排程
  autoSchedule(data) {
    return request.post('/schedule/auto-schedule', data)
  },

  // 手动调整
  manualAdjust(data) {
    return request.post('/schedule/manual-adjust', data)
  },

  // 产能概览
  capacityOverview(params) {
    return request.get('/schedule/capacity-overview', { params })
  },

  // 冲突检查
  conflictCheck(params) {
    return request.get('/schedule/conflict-check', { params })
  },

  // 假设分析
  whatIf(params) {
    return request.get('/schedule/what-if', { params })
  }
}

export const oeeApi = {
  // OEE看板
  dashboard(params) {
    return request.get('/oee/dashboard', { params })
  },

  // OEE趋势
  trend(params) {
    return request.get('/oee/trend', { params })
  },

  // 停机时间分析
  downtime(params) {
    return request.get('/oee/downtime-breakdown', { params })
  },

  // 设备对比
  deviceComparison(params) {
    return request.get('/oee/device-comparison', { params })
  }
}

export default { scheduleApi, oeeApi }
