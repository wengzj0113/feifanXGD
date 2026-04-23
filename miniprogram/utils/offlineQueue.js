/**
 * 离线操作队列
 * 用于在离线状态下缓存操作，网络恢复后自动同步
 */

const localStorage = require('./localStorage')

// 队列存储键名
const QUEUE_KEY = 'offline_queue'
// 最大队列长度
const MAX_QUEUE_SIZE = 100
// 最大重试次数
const MAX_RETRY_COUNT = 3

/**
 * 离线队列项结构
 * {
 *   id: string,          // 唯一ID
 *   type: string,         // 操作类型: 'report' | 'debug' | 'exception'
 *   url: string,          // API URL
 *   method: string,       // 请求方法
 *   data: object,         // 请求数据
 *   timestamp: number,    // 创建时间
 *   retryCount: number,    // 已重试次数
 *   status: string        // 状态: 'pending' | 'syncing' | 'failed'
 * }
 */

/**
 * 获取队列
 */
function getQueue() {
  const queue = localStorage.get(QUEUE_KEY, [])
  return Array.isArray(queue) ? queue : []
}

/**
 * 保存队列
 */
function saveQueue(queue) {
  // 限制队列长度
  if (queue.length > MAX_QUEUE_SIZE) {
    queue = queue.slice(-MAX_QUEUE_SIZE)
  }
  localStorage.set(QUEUE_KEY, queue)
}

/**
 * 添加操作到队列
 * @param {object} item - 队列项
 * @returns {string} - 返回生成的ID
 */
function addToQueue(item) {
  const queue = getQueue()

  const newItem = {
    id: generateId(),
    type: item.type || 'unknown',
    url: item.url,
    method: item.method || 'POST',
    data: item.data || {},
    timestamp: Date.now(),
    retryCount: 0,
    status: 'pending',
    ...item
  }

  queue.push(newItem)
  saveQueue(queue)

  return newItem.id
}

/**
 * 从队列移除
 * @param {string} id - 队列项ID
 */
function removeFromQueue(id) {
  const queue = getQueue()
  const filtered = queue.filter(item => item.id !== id)
  saveQueue(filtered)
}

/**
 * 更新队列项状态
 * @param {string} id - 队列项ID
 * @param {object} updates - 更新内容
 */
function updateQueueItem(id, updates) {
  const queue = getQueue()
  const index = queue.findIndex(item => item.id === id)
  if (index > -1) {
    queue[index] = { ...queue[index], ...updates }
    saveQueue(queue)
  }
}

/**
 * 获取待同步的队列项
 */
function getPendingItems() {
  const queue = getQueue()
  return queue.filter(item => item.status === 'pending')
}

/**
 * 获取队列长度
 */
function getQueueLength() {
  return getQueue().length
}

/**
 * 清空队列
 */
function clearQueue() {
  saveQueue([])
}

/**
 * 生成唯一ID
 */
function generateId() {
  return `${Date.now()}_${Math.random().toString(36).substr(2, 9)}`
}

/**
 * 添加报工操作
 * @param {object} data - 报工数据
 */
function addReport(data) {
  return addToQueue({
    type: 'report',
    url: '/workRecord/report',
    method: 'POST',
    data: data
  })
}

/**
 * 添加调试记录
 * @param {object} data - 调试数据
 */
function addDebug(data) {
  return addToQueue({
    type: 'debug',
    url: '/debugRecord/create',
    method: 'POST',
    data: data
  })
}

/**
 * 添加异常上报
 * @param {object} data - 异常数据
 */
function addException(data) {
  return addToQueue({
    type: 'exception',
    url: '/productionException/create',
    method: 'POST',
    data: data
  })
}

// 导出
module.exports = {
  getQueue,
  addToQueue,
  removeFromQueue,
  updateQueueItem,
  getPendingItems,
  getQueueLength,
  clearQueue,
  addReport,
  addDebug,
  addException,
  MAX_RETRY_COUNT,
  MAX_QUEUE_SIZE
}
