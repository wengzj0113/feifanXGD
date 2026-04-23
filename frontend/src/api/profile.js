import request from './request'

export const profileApi = {
  // 今日报工汇总
  todaySummary() {
    return request.get('/workRecord/mySummary')
  },

  // 我的在产工单
  myOrders(params) {
    return request.get('/workOrder/list', { params })
  },

  // 我的待办工序
  myTodo(params) {
    return request.get('/workOrder/myTodo', { params })
  },

  // 报工记录
  myRecords(params) {
    return request.get('/workRecord/myList', { params })
  },

  // 我的通知
  myNotifications(params) {
    return request.get('/notification/list', { params })
  },

  // 修改密码
  changePassword(data) {
    return request.post('/system/user/changePassword', data)
  },
}

export default profileApi
