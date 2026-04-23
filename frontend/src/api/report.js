import request from './request'

export const reportApi = {
  // 生产进度报表
  production(params) {
    return request.get('/report/production', { params })
  },

  // 调试合格率报表
  debug(params) {
    return request.get('/report/debug', { params })
  },

  // 定制需求交付报表
  demand(params) {
    return request.get('/report/demand', { params })
  },

  // 部件库存报表
  inventory() {
    return request.get('/report/inventory')
  }
}

export default reportApi
