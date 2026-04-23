import axios from 'axios'
import { ElMessage } from 'element-plus'

// ---------------------------------------------------------------------------
// Constants
// ---------------------------------------------------------------------------

/** Default request timeout in milliseconds */
const DEFAULT_TIMEOUT = 30_000

/** Default number of retry attempts for retryable errors */
const DEFAULT_RETRIES = 2

/** Status codes that warrant a retry */
const RETRYABLE_STATUS_CODES = new Set([408, 429, 500, 502, 503, 504])

/** Window during which a request is considered fresh (ms) */
const CACHE_TTL_MS = 60_000

/** Flag to prevent concurrent logout calls */
let isLoggingOut = false

/** Pending 401 requests to retry after token refresh */
let pendingRequests = []

// ---------------------------------------------------------------------------
// Simple in-memory request cache
// ---------------------------------------------------------------------------

/**
 * @typedef {Object} CacheEntry
 * @property {unknown}          data
 * @property {number}           timestamp
 * @property {string}            key
 */

/** @type {Map<string, CacheEntry>} */
const requestCache = new Map()

/**
 * Build a stable cache key from a request config.
 * Only includes method, url, and serialised params (GET) or data (POST).
 * @param {axios.AxiosRequestConfig} config
 * @returns {string}
 */
function buildCacheKey(config) {
  const parts = [config.method?.toUpperCase() ?? 'GET', config.url ?? '']
  if (config.params) parts.push(JSON.stringify(config.params))
  if (config.data) parts.push(JSON.stringify(config.data))
  return parts.join('|')
}

/**
 * Retrieve a cached response if it is still fresh.
 * @param {axios.AxiosRequestConfig} config
 * @returns {unknown | null}
 */
function getCachedResponse(config) {
  if (config.method?.toUpperCase() !== 'GET') return null
  const key = buildCacheKey(config)
  const entry = requestCache.get(key)
  if (!entry) return null
  if (Date.now() - entry.timestamp > CACHE_TTL_MS) {
    requestCache.delete(key)
    return null
  }
  return entry.data
}

/**
 * Store a response in the cache.
 * @param {axios.AxiosRequestConfig} config
 * @param {unknown} data
 */
function setCachedResponse(config, data) {
  if (config.method?.toUpperCase() !== 'GET') return
  const key = buildCacheKey(config)
  requestCache.set(key, { data, timestamp: Date.now(), key })
}

/** Invalidate all cache entries whose URL starts with a given prefix. */
function invalidateCache(urlPrefix) {
  if (!urlPrefix) return
  for (const key of requestCache.keys()) {
    if (key.includes(urlPrefix)) requestCache.delete(key)
  }
}

// ---------------------------------------------------------------------------
// Axios instance
// ---------------------------------------------------------------------------

const request = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: DEFAULT_TIMEOUT,
})

// ---------------------------------------------------------------------------
// Request interceptor
// ---------------------------------------------------------------------------

request.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error),
)

// ---------------------------------------------------------------------------
// Response interceptor
// ---------------------------------------------------------------------------

request.interceptors.response.use(
  (response) => {
    // Blob responses (e.g. PDF downloads) are passed through directly.
    if (response.config.responseType === 'blob') {
      return response.data
    }

    // For GET requests, cache successful responses.
    if (response.config.method?.toUpperCase() === 'GET') {
      setCachedResponse(response.config, response.data)
    }

    return response.data
  },
  async (error) => {
    const originalRequest = error.config

    // Detect axios cancellation
    if (axios.isCancel(error)) {
      return Promise.reject(error)
    }

    // Attempt retry on retryable network / server errors
    if (shouldRetry(error, originalRequest)) {
      originalRequest._retryCount = (originalRequest._retryCount ?? 0) + 1
      const maxRetries =
        /** @type {number} */ (originalRequest.headers['x-retry-count'] ?? DEFAULT_RETRIES)

      if (originalRequest._retryCount <= maxRetries) {
        // Exponential backoff: 300ms, 900ms …
        const delay = 300 * Math.pow(3, originalRequest._retryCount - 1)
        await sleep(delay)
        try {
          return await request(originalRequest)
        } catch (retryError) {
          // If retry also fails, fall through to normal error handling
          error = retryError
        }
      }
    }

    // --- Token refresh on 401 ---
    if (error.response?.status === 401 && !originalRequest._isRefresh) {
      // Queue this request to retry after token refresh
      pendingRequests.push(originalRequest)
      return retryWithFreshToken()
    }

    // Normal status-code error handling (non-401, or 401 on refresh/login endpoints)
    if (error.response) {
      const { status, data } = error.response
      const isLoginPage = window.location.pathname === '/login'

      switch (status) {
        case 401:
          if (isLoginPage) {
            ElMessage.error(data?.message || '用户名或密码错误')
          } else {
            // 401 on login page should not happen (handled above)
            ElMessage.error('登录已过期，请重新登录')
          }
          break
        case 403:
          ElMessage.error('没有权限访问')
          break
        case 404:
          ElMessage.error('请求的资源不存在')
          break
        case 422:
          ElMessage.error(data?.message || '请求参数错误')
          break
        case 429:
          ElMessage.error('请求过于频繁，请稍后再试')
          break
        case 500:
          ElMessage.error('服务器错误')
          break
        default:
          ElMessage.error(data?.message || error.message || '请求失败')
      }
    } else if (error.request) {
      // request was made but no response received (network error, timeout, etc.)
      ElMessage.error('网络错误，请检查网络连接')
    } else {
      ElMessage.error(error.message || '请求失败')
    }

    return Promise.reject(error)
  },
)

// ---------------------------------------------------------------------------
// Token refresh helper
// ---------------------------------------------------------------------------

/**
 * Attempt to refresh the access token, then replay all queued requests.
 * Guarded by isLoggingOut to prevent concurrent logout + refresh races.
 * @returns {Promise<never>}
 */
async function retryWithFreshToken() {
  if (isLoggingOut) {
    return Promise.reject(new Error('Logout in progress'))
  }

  const refreshToken = localStorage.getItem('refreshToken')
  if (!refreshToken) {
    triggerLogout()
    return Promise.reject(new Error('No refresh token'))
  }

  try {
    // Call refresh endpoint directly with refresh token
    const response = await axios.post(
      `${import.meta.env.VITE_API_BASE_URL || '/api'}/auth/refreshToken`,
      { refresh_token: refreshToken },
      { headers: { 'Content-Type': 'application/json' } }
    )

    const { token, refresh_token } = response.data
    localStorage.setItem('token', token)
    if (refresh_token) {
      localStorage.setItem('refreshToken', refresh_token)
    }

    // Retry all pending requests with new token
    const pending = [...pendingRequests]
    pendingRequests = []

    await Promise.allSettled(
      pending.map((config) => {
        config.headers.Authorization = `Bearer ${localStorage.getItem('token')}`
        return request(config)
      })
    )

    return Promise.resolve()
  } catch (refreshError) {
    // Refresh token also invalid — must logout
    pendingRequests = []
    triggerLogout()
    return Promise.reject(refreshError)
  }
}

/**
 * Trigger logout once, using hard redirect for clean slate.
 * Prevents multiple concurrent logout calls.
 */
function triggerLogout() {
  if (isLoggingOut) return
  isLoggingOut = true
  pendingRequests = []
  localStorage.removeItem('token')
  localStorage.removeItem('refreshToken')
  // Use hard redirect to /login to force full app reinit
  window.location.href = '/login'
}

// ---------------------------------------------------------------------------
// Retry helper
// ---------------------------------------------------------------------------

/**
 * Determine whether a failed request should be retried.
 * @param {unknown} error
 * @param {axios.AxiosRequestConfig & { _retryCount?: number }} config
 * @returns {boolean}
 */
function shouldRetry(error, config) {
  if (!config || config._retryCount === undefined) return false
  // Only retry GET requests idempotently
  if (config.method?.toUpperCase() !== 'GET') return false
  // Only retry network/server errors without a response
  if (!error.response) return true
  // Or specific status codes
  return RETRYABLE_STATUS_CODES.has(error.response.status)
}

/** @param {number} ms */
function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms))
}

// ---------------------------------------------------------------------------
// Public API
// ---------------------------------------------------------------------------

/**
 * Perform a GET request, using the cache when available.
 * @param {string} url
 * @param {axios.AxiosRequestConfig} [config]
 * @returns {Promise<unknown>}
 */
request.cachedGet = async (url, config = {}) => {
  const mergedConfig = { ...config, method: 'GET', url }
  const cached = getCachedResponse(mergedConfig)
  if (cached !== null) return cached
  const response = await request.get(url, config)
  return response
}

/**
 * Invalidate cache entries matching a URL prefix.
 * Call this after mutating operations (POST/PUT/DELETE) to keep cache consistent.
 * @param {string} [urlPrefix]
 */
request.invalidateCache = (urlPrefix) => invalidateCache(urlPrefix)

/** Clear the entire request cache. */
request.clearCache = () => requestCache.clear()

export default request
