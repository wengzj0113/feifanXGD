import request from './request'

export const andonApi = {
  // 获取工位列表
  getStationList(params) {
    return request.get('/andon/stations', { params })
  },

  // 获取班组看板
  getStationBoard(params) {
    return request.get('/andon/board', { params })
  },

  // 触发安灯事件
  triggerEvent(data) {
    return request.post('/andon/trigger', null, { params: data })
  },

  // 确认事件
  acknowledgeEvent(eventId) {
    return request.post(`/andon/acknowledge/${eventId}`)
  },

  // 解决事件
  resolveEvent(eventId, data = {}) {
    return request.post(`/andon/resolve/${eventId}`, data)
  },

  // 获取事件历史
  getEventHistory(params) {
    return request.get('/andon/history', { params })
  },

  // 获取SLA统计
  getSlaStatistics(params) {
    return request.get('/andon/sla-statistics', { params })
  },
}

export default andonApi
