import request from './request'

export const approvalApi = {
  // 流程定义列表
  flowList(params) {
    return request.get('/approval/flow/list', { params })
  },

  // 创建流程定义
  createFlow(data) {
    return request.post('/approval/flow/create', data)
  },

  // 我的待审批任务
  myPending(params) {
    return request.get('/approval/task/my-pending', { params })
  },

  // 我提交的申请
  mySubmitted(params) {
    return request.get('/approval/task/my-submitted', { params })
  },

  // 审批历史
  history(params) {
    return request.get('/approval/task/history', { params })
  },

  // 任务详情
  taskDetail(id) {
    return request.get(`/approval/task/detail/${id}`)
  },

  // 发起审批
  start(data) {
    return request.post('/approval/start', data)
  },

  // 审批操作
  action(id, data) {
    return request.post(`/approval/action/${id}`, data)
  },

  // 撤回申请
  cancel(id) {
    return request.post(`/approval/cancel/${id}`)
  }
}

export default approvalApi
