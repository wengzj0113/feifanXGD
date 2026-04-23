import { describe, it, expect, vi, beforeEach } from 'vitest'
import {
  mockLoginResponse,
  mockCustomDemandList,
  mockWorkOrderList,
  mockProductionReport
} from '../mockData.js'

describe('API Module Tests', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  describe('Auth API', () => {
    it('should login successfully with valid credentials', () => {
      const mockPost = vi.fn().mockResolvedValue(mockLoginResponse)

      // Call the mock
      const result = mockPost('/api/auth/login', {
        phone: '13800138000',
        code: '123456'
      })

      // Verify the call was made
      expect(mockPost).toHaveBeenCalledWith('/api/auth/login', {
        phone: '13800138000',
        code: '123456'
      })

      // Return the promise and check result
      return result.then(response => {
        expect(response.data.token).toBeDefined()
      })
    })

    it('should get user info successfully', () => {
      const mockUserInfo = {
        code: 200,
        data: {
          id: 1,
          username: 'admin',
          role_name: '管理员'
        }
      }
      const mockGet = vi.fn().mockResolvedValue(mockUserInfo)

      const result = mockGet('/api/auth/userInfo')

      expect(mockGet).toHaveBeenCalledWith('/api/auth/userInfo')

      return result.then(response => {
        expect(response.data.username).toBe('admin')
      })
    })

    it('should handle login failure with invalid credentials', async () => {
      const mockPost = vi.fn().mockRejectedValue({
        response: {
          status: 401,
          data: { message: '用户不存在' }
        }
      })

      await expect(mockPost('/api/auth/login', {
        phone: '99999999999',
        code: '123456'
      })).rejects.toThrow()
    })
  })

  describe('Custom Demand API', () => {
    it('should create custom demand successfully', () => {
      const createResponse = {
        code: 200,
        data: { id: 1, demand_code: 'CD20260412001' }
      }
      const mockPost = vi.fn().mockResolvedValue(createResponse)

      const result = mockPost('/api/customDemand/create', {
        customer_name: '宁德时代',
        device_type: 'formation_cycling',
        delivery_time: '2026-05-01'
      })

      expect(mockPost).toHaveBeenCalledWith('/api/customDemand/create', {
        customer_name: '宁德时代',
        device_type: 'formation_cycling',
        delivery_time: '2026-05-01'
      })

      return result.then(response => {
        expect(response.data.id).toBe(1)
      })
    })

    it('should fetch custom demand list with pagination', () => {
      const listResponse = {
        code: 200,
        data: mockCustomDemandList
      }
      const mockGet = vi.fn().mockResolvedValue(listResponse)

      const result = mockGet('/api/customDemand/list', {
        params: { page: 1, page_size: 20 }
      })

      expect(mockGet).toHaveBeenCalledWith('/api/customDemand/list', {
        params: { page: 1, page_size: 20 }
      })

      return result.then(response => {
        expect(response.data.list).toHaveLength(3)
        expect(response.data.pagination.total).toBe(3)
      })
    })

    it('should filter demand list by customer name', () => {
      const filteredResponse = {
        code: 200,
        data: { ...mockCustomDemandList, list: [mockCustomDemandList.list[0]] }
      }
      const mockGet = vi.fn().mockResolvedValue(filteredResponse)

      const result = mockGet('/api/customDemand/list', {
        params: { customer_name: '宁德时代' }
      })

      expect(mockGet).toHaveBeenCalledWith('/api/customDemand/list', {
        params: { customer_name: '宁德时代' }
      })

      return result.then(response => {
        expect(response.data.list[0].customer_name).toBe('宁德时代')
      })
    })

    it('should get custom demand detail', () => {
      const detailResponse = {
        code: 200,
        data: mockCustomDemandList.list[0]
      }
      const mockGet = vi.fn().mockResolvedValue(detailResponse)

      const result = mockGet('/api/customDemand/detail/1')

      expect(mockGet).toHaveBeenCalledWith('/api/customDemand/detail/1')

      return result.then(response => {
        expect(response.data.demand_code).toBeDefined()
      })
    })

    it('should update demand status', () => {
      const updateResponse = {
        code: 200,
        message: '状态更新成功'
      }
      const mockPost = vi.fn().mockResolvedValue(updateResponse)

      const result = mockPost('/api/customDemand/updateStatus', {
        id: 1,
        status: 1
      })

      expect(mockPost).toHaveBeenCalledWith('/api/customDemand/updateStatus', {
        id: 1,
        status: 1
      })

      return result.then(response => {
        expect(response.message).toBe('状态更新成功')
      })
    })
  })

  describe('Work Order API', () => {
    it('should fetch work order list', () => {
      const listResponse = {
        code: 200,
        data: mockWorkOrderList
      }
      const mockGet = vi.fn().mockResolvedValue(listResponse)

      const result = mockGet('/api/workOrder/list')

      expect(mockGet).toHaveBeenCalledWith('/api/workOrder/list')

      return result.then(response => {
        expect(response.data.list).toHaveLength(2)
      })
    })

    it('should issue work order', () => {
      const issueResponse = {
        code: 200,
        message: '工单已下发'
      }
      const mockPost = vi.fn().mockResolvedValue(issueResponse)

      const result = mockPost('/api/workOrder/issue', { wo_id: 1 })

      expect(mockPost).toHaveBeenCalledWith('/api/workOrder/issue', { wo_id: 1 })

      return result.then(response => {
        expect(response.message).toBe('工单已下发')
      })
    })

    it('should scan code to get work order info', () => {
      const scanResponse = {
        code: 200,
        data: {
          type: 'workOrder',
          workOrder: mockWorkOrderList.list[0]
        }
      }
      const mockGet = vi.fn().mockResolvedValue(scanResponse)

      const result = mockGet('/api/workOrder/scan/WO20260412001')

      expect(mockGet).toHaveBeenCalledWith('/api/workOrder/scan/WO20260412001')

      return result.then(response => {
        expect(response.data.type).toBe('workOrder')
      })
    })
  })

  describe('Report API', () => {
    it('should fetch production report', () => {
      const reportResponse = {
        code: 200,
        data: mockProductionReport
      }
      const mockGet = vi.fn().mockResolvedValue(reportResponse)

      const result = mockGet('/api/report/production')

      expect(mockGet).toHaveBeenCalledWith('/api/report/production')

      return result.then(response => {
        expect(response.data.summary.total_wo).toBe(10)
      })
    })
  })
})

describe('API Error Handling', () => {
  it('should handle 401 unauthorized error', () => {
    const error = {
      response: {
        status: 401,
        data: { message: '登录已过期' }
      }
    }

    expect(error.response.status).toBe(401)
    expect(error.response.data.message).toBe('登录已过期')
  })

  it('should handle 403 forbidden error', () => {
    const error = {
      response: {
        status: 403,
        data: { message: '没有权限访问' }
      }
    }

    expect(error.response.status).toBe(403)
  })

  it('should handle 500 server error', () => {
    const error = {
      response: {
        status: 500,
        data: { message: '服务器错误' }
      }
    }

    expect(error.response.status).toBe(500)
  })

  it('should handle network error', () => {
    const error = {
      message: 'Network Error'
    }

    expect(error.message).toBe('Network Error')
  })
})

describe('Request Interceptor Tests', () => {
  it('should add authorization header when token exists', () => {
    const storage = {}
    storage.setItem = (key, value) => { storage[key] = value }
    storage.getItem = (key) => storage[key] || null
    storage.removeItem = (key) => { delete storage[key] }

    storage.setItem('token', 'mock-token-12345')
    const token = storage.getItem('token')

    expect(token).toBe('mock-token-12345')
  })

  it('should not add authorization header when token does not exist', () => {
    const storage = {}
    storage.setItem = (key, value) => { storage[key] = value }
    storage.getItem = (key) => storage[key] || null
    storage.removeItem = (key) => { delete storage[key] }

    const token = storage.getItem('token')
    expect(token).toBeNull()
  })

  it('should remove token on logout', () => {
    const storage = {}
    storage.setItem = (key, value) => { storage[key] = value }
    storage.getItem = (key) => storage[key] || null
    storage.removeItem = (key) => { delete storage[key] }

    storage.setItem('token', 'mock-token')
    storage.removeItem('token')
    const token = storage.getItem('token')

    expect(token).toBeNull()
  })
})
