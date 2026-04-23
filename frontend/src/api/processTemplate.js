import request from './request'

export const processTemplateApi = {
  // 工序模板列表
  list(params) {
    return request.get('/processTemplate/list', { params })
  },

  // 获取详情
  detail(id) {
    return request.get(`/processTemplate/${id}`)
  },

  // 创建
  create(data) {
    return request.post('/processTemplate/create', data)
  },

  // 更新基本信息
  update(id, data) {
    return request.put(`/processTemplate/${id}`, data)
  },

  // 更新工序步骤
  updateSteps(id, data) {
    return request.put(`/processTemplate/${id}/steps`, data)
  },

  // 删除
  remove(id) {
    return request.delete(`/processTemplate/${id}`)
  },

  // 下拉选项
  options() {
    return request.get('/processTemplate/options')
  },

  // 匹配模板（工单创建预览用）
  match(productModel, deviceType) {
    return request.get('/processTemplate/match/' + encodeURIComponent(productModel), {
      params: { device_type: deviceType }
    })
  }
}

export default processTemplateApi
