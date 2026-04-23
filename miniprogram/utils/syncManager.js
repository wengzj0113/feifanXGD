/**
 * 数据同步管理器
 * 负责检测网络状态，自动同步离线队列中的操作
 */

const localStorage = require('./localStorage')
const offlineQueue = require('./offlineQueue')

// 同步状态存储键名
const SYNC_STATUS_KEY = 'sync_status'
// 网络状态监听键名
const NETWORK_KEY = 'is_online'
// 同步间隔（毫秒）
const SYNC_INTERVAL = 30 * 1000 // 30秒

// 同步状态
const SYNC_STATUS = {
  IDLE: 'idle',
  SYNCING: 'syncing',
  ERROR: 'error'
}

// 获取应用实例
let app = null
let syncTimer = null
let isSyncing = false

/**
 * 初始化同步管理器
 * @param {object} appInstance - 应用实例
 */
function init(appInstance) {
  app = appInstance

  // 监听网络状态变化
  wx.onNetworkStatusChange((res) => {
    const isOnline = res.isConnected
    localStorage.set(NETWORK_KEY, isOnline)

    if (isOnline) {
      // 网络恢复，尝试同步
      syncQueue()
    } else {
      // 网络断开
      wx.showToast({
        title: '网络已断开，操作已缓存',
        icon: 'none',
        duration: 2000
      })
    }
  })

  // 启动定时同步
  startAutoSync()

  // 尝试立即同步
  syncQueue()
}

/**
 * 检查网络状态
 */
function checkNetwork() {
  return new Promise((resolve) => {
    wx.getNetworkType({
      success: (res) => {
        const isOnline = res.networkType !== 'none'
        localStorage.set(NETWORK_KEY, isOnline)
        resolve(isOnline)
      },
      fail: () => {
        resolve(false)
      }
    })
  })
}

/**
 * 同步离线队列
 */
async function syncQueue() {
  if (isSyncing) return

  const isOnline = await checkNetwork()
  if (!isOnline) return

  const pendingItems = offlineQueue.getPendingItems()
  if (pendingItems.length === 0) return

  isSyncing = true
  updateSyncStatus(SYNC_STATUS.SYNCING)

  let successCount = 0
  let failCount = 0

  for (const item of pendingItems) {
    try {
      // 更新状态为同步中
      offlineQueue.updateQueueItem(item.id, { status: 'syncing' })

      const res = await request(item)

      if (res.statusCode === 200 && res.data.code === 200) {
        // 同步成功，移除队列项
        offlineQueue.removeFromQueue(item.id)
        successCount++
      } else {
        // 同步失败，增加重试次数
        handleSyncFail(item)
        failCount++
      }
    } catch (e) {
      handleSyncFail(item)
      failCount++
    }
  }

  isSyncing = false

  // 更新同步状态
  if (failCount === 0) {
    updateSyncStatus(SYNC_STATUS.IDLE)
    if (successCount > 0) {
      wx.showToast({
        title: `已同步 ${successCount} 条操作`,
        icon: 'success',
        duration: 1500
      })
    }
  } else {
    updateSyncStatus(SYNC_STATUS.ERROR)
  }

  // 保存同步结果
  saveSyncResult({ successCount, failCount, time: Date.now() })
}

/**
 * 处理同步失败
 */
function handleSyncFail(item) {
  const newRetryCount = (item.retryCount || 0) + 1

  if (newRetryCount >= offlineQueue.MAX_RETRY_COUNT) {
    // 超过最大重试次数，标记为失败
    offlineQueue.updateQueueItem(item.id, {
      status: 'failed',
      retryCount: newRetryCount,
      failTime: Date.now()
    })
  } else {
    // 返回待同步状态
    offlineQueue.updateQueueItem(item.id, {
      status: 'pending',
      retryCount: newRetryCount
    })
  }
}

/**
 * 发送请求
 */
function request(item) {
  return new Promise((resolve, reject) => {
    const token = wx.getStorageSync('token')

    wx.request({
      url: `${app?.globalData?.apiBase || ''}${item.url}`,
      method: item.method,
      header: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      },
      data: item.data,
      success: (res) => resolve(res),
      fail: (e) => reject(e)
    })
  })
}

/**
 * 更新同步状态
 */
function updateSyncStatus(status) {
  const syncStatus = localStorage.get(SYNC_STATUS_KEY, {})
  syncStatus.status = status
  syncStatus.lastUpdate = Date.now()
  localStorage.set(SYNC_STATUS_KEY, syncStatus, 60 * 1000) // 1分钟过期
}

/**
 * 保存同步结果
 */
function saveSyncResult(result) {
  const syncResult = localStorage.get('sync_result', [])
  syncResult.unshift(result)
  // 只保留最近10条记录
  if (syncResult.length > 10) {
    syncResult.splice(10)
  }
  localStorage.set('sync_result', syncResult, 7 * 24 * 60 * 60 * 1000) // 7天过期
}

/**
 * 获取同步状态
 */
function getSyncStatus() {
  return localStorage.get(SYNC_STATUS_KEY, { status: SYNC_STATUS.IDLE })
}

/**
 * 获取待同步数量
 */
function getPendingCount() {
  return offlineQueue.getPendingItems().length
}

/**
 * 获取网络状态
 */
function isOnline() {
  return localStorage.get(NETWORK_KEY, true)
}

/**
 * 启动自动同步
 */
function startAutoSync() {
  if (syncTimer) return

  syncTimer = setInterval(() => {
    if (isOnline()) {
      syncQueue()
    }
  }, SYNC_INTERVAL)
}

/**
 * 停止自动同步
 */
function stopAutoSync() {
  if (syncTimer) {
    clearInterval(syncTimer)
    syncTimer = null
  }
}

/**
 * 手动触发同步
 */
async function triggerSync() {
  await syncQueue()
}

/**
 * 获取同步历史
 */
function getSyncHistory() {
  return localStorage.get('sync_result', [])
}

// 导出
module.exports = {
  init,
  checkNetwork,
  syncQueue,
  getSyncStatus,
  getPendingCount,
  isOnline,
  startAutoSync,
  stopAutoSync,
  triggerSync,
  getSyncHistory,
  SYNC_STATUS
}
