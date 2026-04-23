import request from './request'

export const equipmentApi = {
  // 创建设备
  create(data) {
    return request.post('/equipment/create', data)
  },

  // 获取设备列表
  list(params) {
    return request.get('/equipment/list', { params })
  },

  // 获取设备详情
  detail(id) {
    return request.get(`/equipment/detail/${id}`)
  },

  // 更新设备
  update(id, data) {
    return request.put(`/equipment/update/${id}`, data)
  },

  // 删除设备
  delete(id) {
    return request.delete(`/equipment/delete/${id}`)
  },

  // 提交点检
  createCheck(data) {
    return request.post('/equipment/check', data)
  },

  // 获取点检记录
  listChecks(params) {
    return request.get('/equipment/check/list', { params })
  },

  // 提交保养
  createMaintenance(data) {
    return request.post('/equipment/maintenance', data)
  },

  // 更新保养记录
  updateMaintenance(id, data) {
    return request.put(`/equipment/maintenance/${id}`, data)
  },

  // 获取保养记录
  listMaintenances(params) {
    return request.get('/equipment/maintenance/list', { params })
  },

  // 获取设备预警
  getWarnings() {
    return request.get('/equipment/warning')
  }
}

export default equipmentApi
