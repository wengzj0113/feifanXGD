import request from './request'

export const notificationApi = {
  // 通知列表
  list(params) {
    return request.get('/notification/list', { params })
  },

  // 未读数量
  unreadCount() {
    return request.get('/notification/unread-count')
  },

  // 标记已读
  markRead(ids) {
    return request.post('/notification/mark-read', { ids })
  },

  // 全部标记已读
  markAllRead() {
    return request.post('/notification/mark-all-read')
  },

  // 发送通知
  send(data) {
    return request.post('/notification/send', data)
  },

  // 删除通知
  delete(id) {
    return request.delete(`/notification/${id}`)
  }
}

export default notificationApi
