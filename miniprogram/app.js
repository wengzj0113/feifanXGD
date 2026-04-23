// 小程序入口文件
App({
  globalData: {
    apiBase: 'http://localhost:8000/api',
    appName: '飞凡工单MES'
  },

  onLaunch() {
    // 检查登录状态
    const token = wx.getStorageSync('token')
    if (!token) {
      // 未登录，跳转到登录页
      wx.redirectTo({ url: '/pages/login/login' })
    }
  }
})
