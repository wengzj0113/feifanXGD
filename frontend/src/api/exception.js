import request from './request'

/**
 * 异常上报 API
 */
export const exceptionApi = {
  /**
   * 获取异常列表
   */
  list(params) {
    return request.get('/exception/list', { params })
  },

  /**
   * 获取异常详情
   */
  detail(exceptionId) {
    return request.get(`/exception/detail/${exceptionId}`)
  },

  /**
   * 上报异常
   */
  create(data) {
    return request.post('/exception/create', data)
  },

  /**
   * 处理异常
   */
  handle(data) {
    return request.post('/exception/handle', data)
  },

  /**
   * 获取异常统计
   */
  stats() {
    return request.get('/exception/stats')
  }
}

export default exceptionApi
