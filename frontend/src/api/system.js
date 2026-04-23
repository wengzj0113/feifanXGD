import request from './request'

export const systemApi = {
  // 用户管理
  userList(params) {
    return request.get('/system/user/list', { params })
  },
  userDetail(id) {
    return request.get(`/system/user/detail/${id}`)
  },
  userCreate(data) {
    return request.post('/system/user/create', data)
  },
  userUpdate(data) {
    return request.post('/system/user/update', data)
  },
  userDelete(id) {
    return request.post(`/system/user/delete/${id}`)
  },
  resetPassword(id, newPassword) {
    return request.post(`/system/user/resetPassword/${id}`, { new_password: newPassword })
  },
  changePassword(data) {
    return request.post('/system/user/changePassword', data)
  },

  // 角色管理
  roleList() {
    return request.get('/system/role/list')
  },
  roleDetail(id) {
    return request.get(`/system/role/detail/${id}`)
  },
  roleCreate(data) {
    return request.post('/system/role/create', data)
  },
  roleUpdate(data) {
    return request.post('/system/role/update', data)
  },
  roleDelete(id) {
    return request.post(`/system/role/delete/${id}`)
  },

  // 字典类型管理
  dictTypeList(params) {
    return request.get('/system/dict/type/list', { params })
  },
  dictTypeCreate(data) {
    return request.post('/system/dict/type/create', data)
  },
  dictTypeUpdate(data) {
    return request.post('/system/dict/type/update', data)
  },
  dictTypeDelete(id) {
    return request.post(`/system/dict/type/delete/${id}`)
  },

  // 字典项管理
  dictList(params) {
    return request.get('/system/dict/list', { params })
  },
  getDictsByType(typeCode) {
    return request.get(`/system/dict/byType/${typeCode}`)
  },
  dictCreate(data) {
    return request.post('/system/dict/create', data)
  },
  dictUpdate(data) {
    return request.post('/system/dict/update', data)
  },
  dictDelete(id) {
    return request.post(`/system/dict/delete/${id}`)
  },

  // 操作日志
  logList(params) {
    return request.get('/system/log/list', { params })
  }
}

export default systemApi
