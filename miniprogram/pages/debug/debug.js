// 小程序调试记录页面
const app = getApp()

Page({
  data: {
    deviceSerial: '',
    debugType: 'initial',
    debugTypes: [
      { label: '初调', value: 'initial' },
      { label: '老化测试', value: 'aging' },
      { label: '精调', value: 'fine' },
      { label: '校验', value: 'check' }
    ],
    voltageRange: '',
    currentRange: '',
    temperature: '',
    debugResult: 'pass',
    remark: ''
  },

  onLoad(options) {
    if (options.serial) {
      this.setData({ deviceSerial: options.serial })
    }
  },

  // 输入绑定
  onInput(e) {
    const field = e.currentTarget.dataset.field
    this.setData({ [field]: e.detail.value })
  },

  // 选择调试类型
  onDebugTypeChange(e) {
    const index = e.detail.value
    this.setData({ debugType: this.data.debugTypes[index].value })
  },

  // 选择调试结果
  onResultChange(e) {
    this.setData({ debugResult: e.detail.value })
  },

  // 提交调试记录
  async submitRecord() {
    if (!this.data.deviceSerial) {
      wx.showToast({ title: '请输入设备序列号', icon: 'none' })
      return
    }

    wx.showLoading({ title: '提交中...' })

    try {
      const res = await wx.request({
        url: `${app.globalData.apiBase}/debugRecord/create`,
        method: 'POST',
        header: {
          Authorization: `Bearer ${wx.getStorageSync('token')}`,
          'Content-Type': 'application/json'
        },
        data: {
          device_serial: this.data.deviceSerial,
          debug_type: this.data.debugType,
          debug_result: this.data.debugResult,
          debug_param: {
            voltage_range: this.data.voltageRange,
            current_range: this.data.currentRange,
            temperature: this.data.temperature
          },
          remark: this.data.remark
        }
      })

      wx.hideLoading()

      if (res.data.code === 200) {
        wx.showToast({ title: '提交成功', icon: 'success' })
        setTimeout(() => {
          wx.navigateBack()
        }, 1500)
      } else {
        wx.showToast({ title: res.data.message || '提交失败', icon: 'none' })
      }
    } catch (error) {
      wx.hideLoading()
      wx.showToast({ title: '网络错误', icon: 'none' })
    }
  }
})
