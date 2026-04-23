import request from './request'

export const workOrderApi = {
  // 创建工单
  create(data) {
    return request.post('/workOrder/create', data)
  },

  // 查询工单列表
  list(params) {
    return request.get('/workOrder/list', { params })
  },

  // 获取工单详情
  detail(id) {
    return request.get(`/workOrder/detail/${id}`)
  },

  // 下发工单
  issue(data) {
    return request.post('/workOrder/issue', data)
  },

  // 更新工序状态
  updateProcessStatus(data) {
    return request.post('/workOrder/updateProcessStatus', data)
  },

  // 扫码查询
  scan(code) {
    return request.get(`/workOrder/scan/${code}`)
  },

  // 我的待办工序列表
  myTodo(params) {
    return request.get('/workOrder/myTodo', { params })
  },

  // ========== 单品管理 ==========

  // 获取工单下所有单品
  itemList(woId) {
    return request.get(`/workOrder/item/list/${woId}`)
  },

  // 新增单品
  createItem(data) {
    return request.post('/workOrder/item/create', data)
  },

  // 更新单品状态
  updateItemStatus(data) {
    return request.post('/workOrder/item/updateStatus', data)
  },

  // 序列号追溯单品
  traceItem(serialNo) {
    return request.get(`/workOrder/item/trace/${serialNo}`)
  }
}

export default workOrderApi
