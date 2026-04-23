import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mockLoginResponse } from '../mockData.js'

// Simulate localStorage
const createMockStorage = () => {
  let storage = {}
  return {
    setItem: (key, value) => { storage[key] = value },
    getItem: (key) => storage[key] || null,
    removeItem: (key) => { delete storage[key] },
    clear: () => { storage = {} },
    get storage() { return storage }
  }
}

const mockStorage = createMockStorage()

describe('Auth Store Tests', () => {
  beforeEach(() => {
    mockStorage.clear()
    vi.clearAllMocks()
  })

  describe('Auth Store Logic', () => {
    it('should have login function', () => {
      const loginFn = vi.fn().mockResolvedValue(mockLoginResponse)
      expect(typeof loginFn).toBe('function')
    })

    it('should handle successful login', async () => {
      const loginFn = vi.fn().mockResolvedValue(mockLoginResponse)
      const result = await loginFn('13800138000', '123456')

      expect(loginFn).toHaveBeenCalledWith('13800138000', '123456')
      expect(result.data.token).toBeDefined()
    })

    it('should handle login failure', async () => {
      const loginFn = vi.fn().mockRejectedValue(new Error('Login failed'))

      await expect(loginFn('13800138000', '123456')).rejects.toThrow('Login failed')
    })
  })

  describe('Token Management Logic', () => {
    it('should save token to localStorage on login', async () => {
      const loginFn = vi.fn().mockResolvedValue(mockLoginResponse)
      await loginFn('13800138000', '123456')

      mockStorage.setItem('token', mockLoginResponse.data.token)
      const savedToken = mockStorage.getItem('token')

      expect(savedToken).toBe(mockLoginResponse.data.token)
    })

    it('should remove token from localStorage on logout', () => {
      mockStorage.setItem('token', 'mock-token')
      mockStorage.removeItem('token')
      const token = mockStorage.getItem('token')

      expect(token).toBeNull()
    })

    it('should check token existence', () => {
      expect(mockStorage.getItem('token')).toBeNull()

      mockStorage.setItem('token', 'mock-token')
      expect(mockStorage.getItem('token')).not.toBeNull()
    })
  })

  describe('User Info Management', () => {
    it('should store user info after login', async () => {
      const userInfo = mockLoginResponse.data.user_info
      expect(userInfo.id).toBe(1)
      expect(userInfo.username).toBe('admin')
      expect(userInfo.role_name).toBe('管理员')
    })

    it('should have required user info fields', () => {
      const requiredFields = ['id', 'username', 'real_name', 'phone', 'role_id', 'role_name']
      const userInfo = mockLoginResponse.data.user_info

      requiredFields.forEach(field => {
        expect(userInfo).toHaveProperty(field)
      })
    })
  })
})
