import request from './request'

export const customDemandApi = {
  // 创建定制需求
  create(data) {
    return request.post('/customDemand/create', data)
  },

  // 查询定制需求列表
  list(params) {
    return request.get('/customDemand/list', { params })
  },

  // 获取定制需求详情
  detail(id) {
    return request.get(`/customDemand/detail/${id}`)
  },

  // 更新定制需求状态
  updateStatus(data) {
    return request.post('/customDemand/updateStatus', data)
  }
}

export default customDemandApi
