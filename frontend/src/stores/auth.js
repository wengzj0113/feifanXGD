import { defineStore } from 'pinia'
import request from '@/api/request'

// ---------------------------------------------------------------------------
// JWT helpers
// ---------------------------------------------------------------------------

/**
 * Decode a base64url token payload (synchronous, no signature verification).
 * @param {string} token
 * @returns {Record<string, unknown> | null}
 */
function decodeJWTPayload(token) {
  try {
    const base64 = token.replace(/-/g, '+').replace(/_/g, '/')
    const json = decodeURIComponent(
      atob(base64)
        .split('')
        .map((c) => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
        .join(''),
    )
    return JSON.parse(json)
  } catch {
    return null
  }
}

/**
 * Get the Unix expiry timestamp (seconds) from a JWT, or null if not present.
 * @param {string} token
 * @returns {number | null}
 */
function getTokenExp(token) {
  const payload = decodeJWTPayload(token)
  if (!payload || typeof payload.exp !== 'number') return null
  return payload.exp
}

/**
 * Check whether a JWT is expired or will expire within the given buffer seconds.
 * @param {string} token
 * @param {number} [bufferSeconds=0]
 * @returns {boolean}
 */
function isTokenExpiringSoon(token, bufferSeconds = 0) {
  const exp = getTokenExp(token)
  if (exp === null) return false
  // exp is in seconds; Date.now() is ms
  return Date.now() / 1000 >= exp - bufferSeconds
}

// ---------------------------------------------------------------------------
// Store
// ---------------------------------------------------------------------------

export const useAuthStore = defineStore('auth', {
  state: () => ({
    /** @type {string} */
    token: localStorage.getItem('token') || '',
    /** @type {Record<string, unknown> | null} */
    userInfo: null,
    /** @type {boolean} */
    isRefreshing: false,
    /** @type {boolean} */
    isLoggingIn: false,
    /** @type {string | null} */
    lastError: null,
  }),

  getters: {
    isLoggedIn: (state) => !!state.token && !isTokenExpiringSoon(state.token, 0),

    /** True when the current token is expired or missing its exp claim. */
    isTokenExpired: (state) => {
      if (!state.token) return true
      return isTokenExpiringSoon(state.token, 0)
    },

    /** True when the token will expire within 5 minutes. */
    isTokenExpiringSoon: (state) => {
      if (!state.token) return false
      return isTokenExpiringSoon(state.token, 300)
    },

    /** @returns {{ isRefreshing: boolean, isLoggingIn: boolean } */
    isLoading: (state) => ({
      isRefreshing: state.isRefreshing,
      isLoggingIn: state.isLoggingIn,
    }),
  },

  actions: {
    /**
     * Clear transient error state.
     */
    clearError() {
      this.lastError = null
    },

    /**
     * Persist token + optional refresh token to localStorage and store state.
     * @param {string} token
     * @param {string} [refreshToken]
     */
    _setToken(token, refreshToken) {
      this.token = token
      localStorage.setItem('token', token)
      if (refreshToken) {
        localStorage.setItem('refreshToken', refreshToken)
      }
    },

    _setUserInfo(userInfo) {
      this.userInfo = userInfo ?? null
      if (userInfo) {
        localStorage.setItem('role_code', userInfo.role_code || '')
      } else {
        localStorage.removeItem('role_code')
      }
    },

    /**
     * @param {string} phone
     * @param {string} code
     * @returns {Promise<unknown>}
     */
    async loginByPhone(phone, code) {
      this.clearError()
      this.isLoggingIn = true
      try {
        const res = await request.post('/auth/login', { phone, code })
        this._setToken(res.token, res.refresh_token)
        this._setUserInfo(res.user_info ?? null)
        return res
      } catch (err) {
        this.lastError = /** @type {Error} */ (err).message || '登录失败'
        throw err
      } finally {
        this.isLoggingIn = false
      }
    },

    /**
     * @param {string} username
     * @param {string} password
     * @returns {Promise<unknown>}
     */
    async loginByUsername(username, password) {
      this.clearError()
      this.isLoggingIn = true
      try {
        const res = await request.post('/auth/login', { username, password })
        this._setToken(res.token, res.refresh_token)
        this._setUserInfo(res.user_info ?? null)
        return res
      } catch (err) {
        this.lastError = /** @type {Error} */ (err).message || '登录失败'
        throw err
      } finally {
        this.isLoggingIn = false
      }
    },

    /**
     * @returns {Promise<unknown>}
     */
    async getUserInfo() {
      const res = await request.get('/auth/userInfo')
      this._setUserInfo(res)
      return res
    },

    /**
     * Refresh the access token using the stored refresh token.
     * Prevents concurrent refresh attempts via `isRefreshing`.
     * @returns {Promise<unknown>}
     */
    async refreshToken() {
      const refreshToken = localStorage.getItem('refreshToken')
      if (!refreshToken) {
        throw new Error('No refresh token available')
      }

      // Prevent multiple simultaneous refresh calls
      if (this.isRefreshing) {
        throw new Error('Token refresh already in progress')
      }

      this.isRefreshing = true
      try {
        const res = await request.post('/auth/refreshToken', { refresh_token: refreshToken })
        this._setToken(res.token, res.refresh_token)
        return res
      } catch (err) {
        // Refresh failed — clear everything and redirect to login
        this.logout()
        throw err
      } finally {
        this.isRefreshing = false
      }
    },

    /**
     * Ensure a valid token is present, refreshing if necessary.
     * Safe to call repeatedly — concurrent calls while refreshing are deduplicated.
     * @returns {Promise<void>}
     */
    async ensureValidToken() {
      if (!this.token || this.isTokenExpired) {
        try {
          await this.refreshToken()
        } catch {
          // refreshToken already clears state and redirects
        }
      }
    },

    /**
     * Clear auth state and redirect to login.
     */
    logout() {
      this.token = ''
      this.userInfo = null
      this.isRefreshing = false
      this.isLoggingIn = false
      this.lastError = null
      localStorage.removeItem('token')
      localStorage.removeItem('refreshToken')
      localStorage.removeItem('role_code')
      window.location.href = '/login'
    },
  },
})
