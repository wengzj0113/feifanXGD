import request from './request'

/**
 * 设计图纸管理 API
 */
export const designFileApi = {
  /**
   * 获取设计文件列表
   */
  list(params) {
    return request.get('/design/list', { params })
  },

  /**
   * 获取设计文件详情
   */
  detail(fileId) {
    return request.get(`/design/detail/${fileId}`)
  },

  /**
   * 上传设计文件
   */
  upload(formData) {
    return request.post('/design/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  /**
   * 更新设计文件信息
   */
  update(data) {
    return request.post('/design/update', data)
  },

  /**
   * 删除设计文件（软删除）
   */
  delete(fileId) {
    return request.post(`/design/delete/${fileId}`)
  },

  /**
   * 获取文件预览URL
   */
  previewUrl(fileId) {
    const baseUrl = import.meta.env.VITE_API_BASE_URL || '/api'
    const token = localStorage.getItem('token')
    return `${baseUrl}/design/preview/${fileId}?token=${token}`
  }
}

export default designFileApi
