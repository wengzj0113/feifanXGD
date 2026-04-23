import request from './request'

export const dashboardApi = {
  // 获取仪表盘统计数据
  stats() {
    return request.get('/report/dashboard')
  },

  // 获取工单统计
  workOrderStats() {
    return request.get('/report/workOrderStats')
  },

  // 获取生产趋势
  productionTrend(params) {
    return request.get('/report/productionTrend', { params })
  },

  // 获取工单列表
  workOrderList(params) {
    return request.get('/workOrder/list', { params })
  },

  // 获取异常统计
  exceptionStats() {
    return request.get('/exception/stats')
  }
}

export default dashboardApi
