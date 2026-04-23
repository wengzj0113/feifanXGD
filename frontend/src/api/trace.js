import request from './request'

export const traceApi = {
  /**
   * 获取设备追溯详情
   * @param {string} deviceSerial - 设备序列号
   */
  detail(deviceSerial) {
    return request.get(`/trace/detail/${deviceSerial}`)
  },

  /**
   * 导出追溯报告
   * @param {string} deviceSerial - 设备序列号
   * @param {string} format - 导出格式: json 或 pdf
   * @returns {Promise<Blob>} - PDF格式返回Blob，JSON格式返回数据
   */
  export(deviceSerial, format = 'pdf') {
    return request.get(`/trace/export/${deviceSerial}`, {
      params: { format },
      responseType: format === 'pdf' ? 'blob' : 'json'
    })
  },

  /**
   * 下载追溯报告PDF
   * @param {string} deviceSerial - 设备序列号
   */
  async downloadPdf(deviceSerial) {
    const response = await request.get(`/trace/export/${deviceSerial}`, {
      params: { format: 'pdf' },
      responseType: 'blob'
    })
    // 创建下载链接
    const blob = new Blob([response], { type: 'application/pdf' })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `追溯报告_${deviceSerial}_${new Date().toISOString().slice(0, 10).replace(/-/g, '')}.pdf`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
  }
}

export default traceApi
