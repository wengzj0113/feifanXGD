import request from './request'

export const debugApi = {
  // 提交调试记录
  create(data) {
    return request.post('/debugRecord/create', data)
  },

  // 提交复调记录
  reDebug(data) {
    return request.post('/debugRecord/reDebug', data)
  },

  // 我的调试记录
  myList(params) {
    return request.get('/debugRecord/myList', { params })
  },

  // 调试记录列表
  list(params) {
    return request.get('/debugRecord/list', { params })
  },

  // 调试参数模板列表
  templateList(params) {
    return request.get('/debugRecord/template/list', { params })
  },

  // 获取模板详情
  templateDetail(templateId) {
    return request.get(`/debugRecord/template/detail/${templateId}`)
  },

  // 创建模板
  createTemplate(data) {
    return request.post('/debugRecord/template/create', data)
  },

  // 更新模板
  updateTemplate(data) {
    return request.post('/debugRecord/template/update', data)
  },

  // 删除模板
  deleteTemplate(templateId) {
    return request.post(`/debugRecord/template/delete/${templateId}`)
  }
}

export const workRecordApi = {
  // 提交报工
  report(data) {
    return request.post('/workRecord/report', data)
  },

  // 我的报工记录
  myList(params) {
    return request.get('/workRecord/myList', { params })
  },

  // 报工记录列表
  list(params) {
    return request.get('/workRecord/list', { params })
  },

  // 我的今日报工统计
  mySummary() {
    return request.get('/workRecord/mySummary')
  }
}

export const traceApi = {
  // 设备追溯详情
  detail(deviceSerial) {
    return request.get(`/trace/detail/${deviceSerial}`)
  },

  // 导出追溯报告
  export(deviceSerial) {
    return request.get(`/trace/export/${deviceSerial}`)
  }
}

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
  inventory(params) {
    return request.get('/report/inventory', { params })
  }
}

export default {
  debugApi,
  workRecordApi,
  traceApi,
  reportApi
}
