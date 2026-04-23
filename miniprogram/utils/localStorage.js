/**
 * 本地存储封装
 * 提供同步/异步两种接口，支持过期时间控制
 */

// 存储前缀
const PREFIX = 'mes_'

// 默认过期时间（毫秒）- 24小时
const DEFAULT_EXPIRE = 24 * 60 * 60 * 1000

/**
 * 设置本地存储
 * @param {string} key - 键名
 * @param {any} value - 值（会自动JSON序列化）
 * @param {number} expire - 过期时间（毫秒），默认24小时
 */
function set(key, value, expire = DEFAULT_EXPIRE) {
  const data = {
    value: value,
    expire: expire > 0 ? Date.now() + expire : 0
  }
  try {
    wx.setStorageSync(PREFIX + key, data)
    return true
  } catch (e) {
    console.error('Storage set error:', e)
    return false
  }
}

/**
 * 获取本地存储
 * @param {string} key - 键名
 * @param {any} defaultValue - 默认值（过期或不存在时返回）
 * @returns {any}
 */
function get(key, defaultValue = null) {
  try {
    const data = wx.getStorageSync(PREFIX + key)
    if (!data) return defaultValue

    // 检查过期
    if (data.expire && data.expire > 0 && Date.now() > data.expire) {
      remove(key)
      return defaultValue
    }

    return data.value
  } catch (e) {
    console.error('Storage get error:', e)
    return defaultValue
  }
}

/**
 * 移除指定存储
 * @param {string} key - 键名
 */
function remove(key) {
  try {
    wx.removeStorageSync(PREFIX + key)
    return true
  } catch (e) {
    console.error('Storage remove error:', e)
    return false
  }
}

/**
 * 清空所有本地存储
 */
function clear() {
  try {
    // 只清除带有前缀的存储
    const info = wx.getStorageInfoSync()
    info.keys.forEach(key => {
      if (key.startsWith(PREFIX)) {
        wx.removeStorageSync(key)
      }
    })
    return true
  } catch (e) {
    console.error('Storage clear error:', e)
    return false
  }
}

/**
 * 获取存储信息
 */
function getInfo() {
  try {
    return wx.getStorageInfoSync()
  } catch (e) {
    console.error('Storage getInfo error:', e)
    return { keys: [], currentSize: 0, limitSize: 0 }
  }
}

/**
 * 异步设置
 */
function setAsync(key, value, expire = DEFAULT_EXPIRE) {
  return new Promise((resolve, reject) => {
    const data = {
      value: value,
      expire: expire > 0 ? Date.now() + expire : 0
    }
    wx.setStorage({
      key: PREFIX + key,
      data: data,
      success: () => resolve(true),
      fail: (e) => {
        console.error('Storage setAsync error:', e)
        reject(e)
      }
    })
  })
}

/**
 * 异步获取
 */
function getAsync(key, defaultValue = null) {
  return new Promise((resolve, reject) => {
    wx.getStorage({
      key: PREFIX + key,
      success: (res) => {
        const data = res.data
        if (!data) {
          resolve(defaultValue)
          return
        }
        if (data.expire && data.expire > 0 && Date.now() > data.expire) {
          wx.removeStorage({ key: PREFIX + key })
          resolve(defaultValue)
          return
        }
        resolve(data.value)
      },
      fail: () => resolve(defaultValue)
    })
  })
}

// 导出
module.exports = {
  set,
  get,
  remove,
  clear,
  getInfo,
  setAsync,
  getAsync,
  PREFIX,
  DEFAULT_EXPIRE
}
