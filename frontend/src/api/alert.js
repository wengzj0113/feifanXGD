import request from './request'

export const alertApi = {
  // 获取交期预警列表
  getDeliveryWarnings(params) {
    return request.get('/alerts/delivery', { params })
  },

  // 获取超期工单汇总
  getOverdueSummary(params) {
    return request.get('/alerts/overdue-summary', { params })
  },

  // 获取未来N天交付预测
  getWeeklyForecast(params) {
    return request.get('/alerts/weekly-forecast', { params })
  },
}

export default alertApi
