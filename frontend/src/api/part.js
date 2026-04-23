import request from './request'

export const partApi = {
  // 创建部件
  create(data) {
    return request.post('/nonStdPart/create', data)
  },

  // 查询部件列表
  list(params) {
    return request.get('/nonStdPart/list', { params })
  },

  // 获取部件详情
  detail(id) {
    return request.get(`/nonStdPart/detail/${id}`)
  },

  // 入库
  inventoryIn(data) {
    return request.post('/inventory/in', data)
  },

  // 出库
  inventoryOut(data) {
    return request.post('/inventory/out', data)
  },

  // 齐套检查
  checkKitting(woId) {
    return request.get(`/inventory/check/${woId}`)
  },

  // 库存列表
  inventoryList(params) {
    return request.get('/inventory/list', { params })
  }
}

export default partApi
