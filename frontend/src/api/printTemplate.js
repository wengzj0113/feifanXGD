import request from './request'

export const printTemplateApi = {
  // 创建模板
  create(data) {
    return request.post('/printTemplate/create', data)
  },

  // 获取模板列表
  list(params) {
    return request.get('/printTemplate/list', { params })
  },

  // 获取模板详情
  detail(id) {
    return request.get(`/printTemplate/detail/${id}`)
  },

  // 更新模板
  update(id, data) {
    return request.put(`/printTemplate/update/${id}`, data)
  },

  // 删除模板
  delete(id) {
    return request.delete(`/printTemplate/delete/${id}`)
  },

  // 预览标签
  preview(data) {
    return request.post('/printTemplate/preview', data)
  },

  // 批量打印
  batchPrint(data) {
    return request.post('/printTemplate/batchPrint', data)
  }
}

export default printTemplateApi
