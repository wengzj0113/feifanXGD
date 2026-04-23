import request from './request'

export const pieceRateApi = {
  // 创建计件配置
  createConfig(data) {
    return request.post('/pieceRate/config/create', data)
  },

  // 获取配置列表
  listConfigs(params) {
    return request.get('/pieceRate/config/list', { params })
  },

  // 更新配置
  updateConfig(id, data) {
    return request.put(`/pieceRate/config/update/${id}`, data)
  },

  // 删除配置
  deleteConfig(id) {
    return request.delete(`/pieceRate/config/delete/${id}`)
  },

  // 计算工人计件工资
  calculate(workerId, params) {
    return request.get('/pieceRate/calculate', { params: { worker_id: workerId, ...params } })
  },

  // 获取工资统计报表
  statistics(params) {
    return request.get('/pieceRate/statistics', { params })
  },

  // 获取工人工资明细
  workerDetail(workerId, params) {
    return request.get(`/pieceRate/worker/${workerId}`, { params })
  },

  // 生成计件工资记录
  generate(params) {
    return request.post('/pieceRate/generate', null, { params })
  }
}

export default pieceRateApi
