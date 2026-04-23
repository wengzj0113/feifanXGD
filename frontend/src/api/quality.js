import request from './request'

export const qualityApi = {
  // 质检记录列表
  list(params) {
    return request.get('/quality/list', { params })
  },

  // IQC列表
  iqcList(params) {
    return request.get('/quality/iqc/list', { params })
  },

  // PQC列表
  pqcList(params) {
    return request.get('/quality/pqc/list', { params })
  },

  // OQC列表
  oqcList(params) {
    return request.get('/quality/oqc/list', { params })
  },

  // 质检记录详情
  detail(id) {
    return request.get(`/quality/detail/${id}`)
  },

  // 创建质检记录
  create(data) {
    return request.post('/quality/create', data)
  },

  // 创建IQC
  createIqc(data) {
    return request.post('/quality/iqc/create', data)
  },

  // 创建PQC
  createPqc(data) {
    return request.post('/quality/pqc/create', data)
  },

  // 创建OQC
  createOqc(data) {
    return request.post('/quality/oqc/create', data)
  },

  // 更新检验项
  updateItems(id, items) {
    return request.post(`/quality/update-items/${id}`, items)
  },

  // 提交检验结果
  submit(data) {
    return request.post('/quality/submit', data)
  },

  // 开始检验
  start(id) {
    return request.post('/quality/start', { id })
  },

  // 取消检验
  cancel(id) {
    return request.post(`/quality/cancel/${id}`)
  },

  // 质检统计
  stats(params) {
    return request.get('/quality/stats', { params })
  },

  // 质量统计报表
  statistics(params) {
    return request.get('/quality/statistics', { params })
  },

  // 供应商质检记录
  supplierQuality(supplierId, params) {
    return request.get(`/quality/supplier/${supplierId}`, { params })
  },

  // 质检标准列表
  standardList(params) {
    return request.get('/quality/standard/list', { params })
  },

  // 创建质检标准
  createStandard(data) {
    return request.post('/quality/standard/create', data)
  },

  // 删除质检标准
  deleteStandard(id) {
    return request.post(`/quality/standard/delete/${id}`)
  },

  // 根据物料获取质检标准
  getStandardByPart(params) {
    return request.get('/quality/standard/by-part', { params })
  }
}

export default qualityApi
