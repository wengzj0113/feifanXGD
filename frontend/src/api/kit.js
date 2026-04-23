import request from './request'

export const kitApi = {
  // 检查工单齐套性
  check(woId) {
    return request.get(`/kit/check/${woId}`)
  },

  // 获取齐套检查历史
  history(woId) {
    return request.get(`/kit/history/${woId}`)
  },

  // 记录齐套检查
  record(data) {
    return request.post('/kit/record', data)
  },

  // 更新齐套状态
  updateStatus(data) {
    return request.post('/kit/update-status', data)
  }
}

export default kitApi
