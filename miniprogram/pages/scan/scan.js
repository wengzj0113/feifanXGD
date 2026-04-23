// 小程序扫码报工页面
const app = getApp()
const localStorage = require('../../utils/localStorage')
const offlineQueue = require('../../utils/offlineQueue')
const syncManager = require('../../utils/syncManager')

Page({
  data: {
    hasScanned: false,
    scanResult: null,
    processList: [],
    selectedProcess: null,
    workOrderInfo: null,
    isOnline: true,
    pendingCount: 0,
    syncStatus: 'idle'
  },

  onLoad() {
    this.checkLogin()
    this.initOfflineSupport()
  },

  onShow() {
    // 每次显示页面时更新网络状态
    this.updateNetworkStatus()
  },

  onUnload() {
    // 清理定时器
  },

  checkLogin() {
    const token = wx.getStorageSync('token')
    if (!token) {
      wx.redirectTo({ url: '/pages/login/login' })
    }
  },

  initOfflineSupport() {
    // 初始化同步管理器
    syncManager.init(app)

    // 更新待同步数量
    this.updatePendingCount()
  },

  updateNetworkStatus() {
    const isOnline = syncManager.isOnline()
    const pendingCount = syncManager.getPendingCount()
    const syncStatus = syncManager.getSyncStatus()

    this.setData({
      isOnline,
      pendingCount,
      syncStatus: syncStatus.status
    })
  },

  updatePendingCount() {
    const pendingCount = offlineQueue.getQueueLength()
    this.setData({ pendingCount })
  },

  // 扫码成功回调
  onScanCode(e) {
    const result = e.detail.result
    if (!result) {
      wx.showToast({ title: '扫码失败', icon: 'none' })
      return
    }

    this.queryWorkOrder(result)
  },

  // 使用微信扫一扫
  scanWithWx() {
    wx.scanCode({
      success: (res) => {
        const code = res.result
        this.queryWorkOrder(code)
      },
      fail: () => {
        wx.showToast({ title: '扫码失败', icon: 'none' })
      }
    })
  },

  // 查询工单信息
  async queryWorkOrder(code) {
    wx.showLoading({ title: '查询中...' })

    try {
      const res = await this.request({
        url: '/workOrder/scan/' + code,
        method: 'GET'
      })

      wx.hideLoading()

      if (res.code === 200) {
        this.setData({
          hasScanned: true,
          scanResult: res.data,
          workOrderInfo: res.data.workOrder,
          processList: res.data.processes || []
        })

        // 缓存工单信息
        localStorage.set('last_work_order', res.data.workOrder, 60 * 60 * 1000)
      } else {
        wx.showToast({ title: res.message || '查询失败', icon: 'none' })
      }
    } catch (error) {
      wx.hideLoading()

      // 网络错误，检查是否有缓存
      const cached = localStorage.get('last_work_order')
      if (cached && cached.wo_code === code) {
        this.setData({
          hasScanned: true,
          workOrderInfo: cached,
          processList: []
        })
        wx.showToast({ title: '离线模式，使用缓存数据', icon: 'none' })
      } else {
        wx.showToast({ title: '网络错误', icon: 'none' })
      }
    }
  },

  // 选择工序
  selectProcess(e) {
    const index = e.detail.value
    const process = this.data.processList[index]
    this.setData({ selectedProcess: process })
  },

  // 开工
  async startWork() {
    if (!this.data.selectedProcess) {
      wx.showToast({ title: '请选择工序', icon: 'none' })
      return
    }

    await this.submitReport(1) // 1 = 开工
  },

  // 完工
  async finishWork() {
    if (!this.data.selectedProcess) {
      wx.showToast({ title: '请选择工序', icon: 'none' })
      return
    }

    await this.submitReport(2) // 2 = 完工
  },

  // 不良品上报
  showBadReport() {
    wx.showModal({
      title: '不良品上报',
      editable: true,
      placeholderText: '请输入不良原因',
      success: async (res) => {
        if (res.confirm && res.content) {
          await this.submitBadReport(res.content)
        }
      }
    })
  },

  // 提交报工
  async submitReport(reportType) {
    const process = this.data.selectedProcess
    const data = {
      wo_id: this.data.workOrderInfo.id,
      process_id: process.id,
      report_type: reportType,
      scan_code: this.data.scanResult?.scan_code
    }

    wx.showLoading({ title: '提交中...' })

    try {
      const res = await this.request({
        url: '/workRecord/report',
        method: 'POST',
        data: data
      })

      wx.hideLoading()

      if (res.code === 200) {
        wx.showToast({ title: '提交成功', icon: 'success' })
        setTimeout(() => {
          this.resetScan()
        }, 1500)
      } else {
        wx.showToast({ title: res.message || '提交失败', icon: 'none' })
      }
    } catch (error) {
      wx.hideLoading()

      // 网络错误，添加到离线队列
      this.addToOfflineQueue('report', data)
    }
  },

  // 提交不良品
  async submitBadReport(reason) {
    const data = {
      wo_id: this.data.workOrderInfo.id,
      process_id: this.data.selectedProcess?.id,
      report_type: 3, // 3 = 不良
      bad_reason: reason
    }

    wx.showLoading({ title: '提交中...' })

    try {
      const res = await this.request({
        url: '/workRecord/report',
        method: 'POST',
        data: data
      })

      wx.hideLoading()

      if (res.code === 200) {
        wx.showToast({ title: '提交成功', icon: 'success' })
      } else {
        wx.showToast({ title: res.message || '提交失败', icon: 'none' })
      }
    } catch (error) {
      wx.hideLoading()

      // 网络错误，添加到离线队列
      this.addToOfflineQueue('exception', data)
    }
  },

  // 添加到离线队列
  addToOfflineQueue(type, data) {
    if (type === 'report') {
      offlineQueue.addReport(data)
    } else if (type === 'exception') {
      offlineQueue.addException(data)
    }

    this.updatePendingCount()

    wx.showToast({
      title: '网络离线，操作已缓存',
      icon: 'none',
      duration: 2000
    })
  },

  // 发送请求（支持离线缓存）
  request(options) {
    const token = wx.getStorageSync('token')

    return new Promise((resolve, reject) => {
      wx.request({
        url: `${app.globalData.apiBase}${options.url}`,
        method: options.method || 'GET',
        header: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        data: options.data || {},
        success: (res) => {
          if (res.statusCode === 200) {
            resolve(res.data)
          } else {
            reject(new Error(`Request failed: ${res.statusCode}`))
          }
        },
        fail: (error) => {
          reject(error)
        }
      })
    })
  },

  // 重置扫码
  resetScan() {
    this.setData({
      hasScanned: false,
      scanResult: null,
      processList: [],
      selectedProcess: null,
      workOrderInfo: null
    })
  },

  // 查看工单详情
  viewDetail() {
    const woId = this.data.workOrderInfo.id
    wx.navigateTo({
      url: `/pages/workOrder/detail?id=${woId}`
    })
  },

  // 手动同步
  async manualSync() {
    if (this.data.pendingCount === 0) {
      wx.showToast({ title: '没有待同步的操作', icon: 'none' })
      return
    }

    wx.showLoading({ title: '同步中...' })
    await syncManager.triggerSync()
    wx.hideLoading()

    this.updatePendingCount()
    this.updateNetworkStatus()
  },

  // 查看同步状态
  showSyncStatus() {
    const pendingCount = this.data.pendingCount
    const history = syncManager.getSyncHistory()

    if (pendingCount === 0) {
      wx.showToast({ title: '所有操作已同步', icon: 'success' })
      return
    }

    wx.showModal({
      title: '同步状态',
      content: `待同步操作: ${pendingCount} 条\n\n最近同步结果:\n${history.slice(0, 3).map(h =>
        `成功: ${h.successCount}, 失败: ${h.failCount}`
      ).join('\n') || '暂无记录'}`,
      confirmText: '立即同步',
      cancelText: '关闭',
      success: (res) => {
        if (res.confirm) {
          this.manualSync()
        }
      }
    })
  }
})
