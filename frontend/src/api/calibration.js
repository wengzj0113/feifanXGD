import request from './request'

/**
 * 校验证书管理 API
 */
export const calibrationApi = {
  /**
   * 校验证书列表
   */
  list(params) {
    return request.get('/calibration/list', { params })
  },

  /**
   * 获取校验证书详情
   */
  detail(certId) {
    return request.get(`/calibration/detail/${certId}`)
  },

  /**
   * 根据设备序列号获取校验证书
   */
  getByDevice(deviceSerial) {
    return request.get(`/calibration/device/${deviceSerial}`)
  },

  /**
   * 上传校验证书
   */
  upload(formData) {
    return request.post('/calibration/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  /**
   * 更新校验证书
   */
  update(data) {
    return request.post('/calibration/update', data)
  },

  /**
   * 删除校验证书（软删除）
   */
  delete(certId) {
    return request.post(`/calibration/delete/${certId}`)
  },

  /**
   * 预览证书文件
   */
  previewUrl(certId) {
    // 返回证书预览URL
    const baseUrl = import.meta.env.VITE_API_BASE_URL || '/api'
    const token = localStorage.getItem('token')
    return `${baseUrl}/upload/preview/${certId}?token=${token}`
  }
}

export default calibrationApi
