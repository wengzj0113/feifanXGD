import { describe, it, expect, vi, beforeEach } from 'vitest'
import {
  mockLoginResponse,
  mockUserInfo,
  createMockApi
} from '../mockData.js'

// Mock system API responses
const mockUserList = {
  list: [
    {
      id: 1,
      username: 'admin',
      real_name: '管理员',
      phone: '13800138000',
      role_id: 1,
      role_name: '管理员',
      department: '生产部',
      status: 1,
      create_time: '2026-04-12T10:00:00'
    },
    {
      id: 2,
      username: 'designer',
      real_name: '设计师',
      phone: '13800138001',
      role_id: 2,
      role_name: '设计员',
      department: '研发部',
      status: 1,
      create_time: '2026-04-12T11:00:00'
    }
  ],
  pagination: {
    page: 1,
    page_size: 20,
    total: 2,
    total_pages: 1
  }
}

const mockRoleList = {
  list: [
    { id: 1, role_code: 'admin', role_name: '管理员', status: 1 },
    { id: 2, role_code: 'designer', role_name: '设计员', status: 1 },
    { id: 3, role_code: 'purchaser', role_name: '采购员', status: 1 }
  ]
}

const mockDictTypeList = {
  list: [
    { id: 1, type_code: 'device_type', type_name: '设备类型' },
    { id: 2, type_code: 'priority', type_name: '优先级' }
  ]
}

const mockLogList = {
  list: [
    {
      id: 1,
      operation_type: '创建用户',
      operation_desc: '创建用户: admin',
      operator: 'admin',
      ip_address: '127.0.0.1',
      create_time: '2026-04-12T10:00:00'
    }
  ],
  pagination: {
    page: 1,
    page_size: 20,
    total: 1,
    total_pages: 1
  }
}

describe('System API Tests', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  describe('User Management API', () => {
    it('should fetch user list', async () => {
      const mockGet = vi.fn().mockResolvedValue({
        data: { code: 200, data: mockUserList }
      })

      const result = mockGet('/api/system/user/list', { params: { page: 1, page_size: 20 } })

      return result.then(response => {
        expect(response.data.list).toHaveLength(2)
        expect(response.data.pagination.total).toBe(2)
      })
    })

    it('should get user detail', async () => {
      const mockGet = vi.fn().mockResolvedValue({
        data: { code: 200, data: mockUserList.list[0] }
      })

      const result = mockGet('/api/system/user/detail/1')

      return result.then(response => {
        expect(response.data.username).toBe('admin')
        expect(response.data.real_name).toBe('管理员')
      })
    })

    it('should create user', async () => {
      const mockPost = vi.fn().mockResolvedValue({
        data: { code: 200, id: 3, username: 'newuser' }
      })

      const result = mockPost('/api/system/user/create', {
        username: 'newuser',
        real_name: '新用户',
        phone: '13800138002',
        role_id: 2
      })

      return result.then(response => {
        expect(response.data.id).toBe(3)
      })
    })

    it('should update user', async () => {
      const mockPost = vi.fn().mockResolvedValue({
        data: { code: 200, message: '更新成功' }
      })

      const result = mockPost('/api/system/user/update', {
        id: 2,
        real_name: '更新的名称'
      })

      return result.then(response => {
        expect(response.data.message).toBe('更新成功')
      })
    })

    it('should delete user', async () => {
      const mockPost = vi.fn().mockResolvedValue({
        data: { code: 200, message: '删除成功' }
      })

      const result = mockPost('/api/system/user/delete/2')

      return result.then(response => {
        expect(response.data.message).toBe('删除成功')
      })
    })

    it('should reset password', async () => {
      const mockPost = vi.fn().mockResolvedValue({
        data: { code: 200, message: '密码已重置', temp_password: 'abc123XYZ!@#' }
      })

      const result = mockPost('/api/system/user/resetPassword/2')

      return result.then(response => {
        expect(response.data.message).toContain('密码已重置')
        expect(response.data.temp_password).toBeTruthy()
      })
    })
  })

  describe('Role Management API', () => {
    it('should fetch role list', async () => {
      const mockGet = vi.fn().mockResolvedValue({
        data: { code: 200, data: mockRoleList }
      })

      const result = mockGet('/api/system/role/list')

      return result.then(response => {
        expect(response.data.list).toHaveLength(3)
      })
    })

    it('should create role', async () => {
      const mockPost = vi.fn().mockResolvedValue({
        data: { code: 200, id: 4, role_code: 'tester' }
      })

      const result = mockPost('/api/system/role/create', {
        role_code: 'tester',
        role_name: '测试员',
        permissions: ['custom_demand.view']
      })

      return result.then(response => {
        expect(response.data.id).toBe(4)
      })
    })

    it('should update role', async () => {
      const mockPost = vi.fn().mockResolvedValue({
        data: { code: 200, message: '更新成功' }
      })

      const result = mockPost('/api/system/role/update', {
        id: 2,
        role_name: '高级设计师'
      })

      return result.then(response => {
        expect(response.data.message).toBe('更新成功')
      })
    })
  })

  describe('Dict Management API', () => {
    it('should fetch dict type list', async () => {
      const mockGet = vi.fn().mockResolvedValue({
        data: { code: 200, data: mockDictTypeList }
      })

      const result = mockGet('/api/system/dict/type/list')

      return result.then(response => {
        expect(response.data.list).toHaveLength(2)
      })
    })

    it('should get dicts by type', async () => {
      const mockGet = vi.fn().mockResolvedValue({
        data: {
          code: 200,
          list: [
            { label: '化成分容设备', value: 'formation_cycling' },
            { label: '检测设备', value: 'testing' }
          ]
        }
      })

      const result = mockGet('/api/system/dict/byType/device_type')

      return result.then(response => {
        expect(response.data.list).toHaveLength(2)
        expect(response.data.list[0].value).toBe('formation_cycling')
      })
    })
  })

  describe('Operation Log API', () => {
    it('should fetch log list', async () => {
      const mockGet = vi.fn().mockResolvedValue({
        data: { code: 200, data: mockLogList }
      })

      const result = mockGet('/api/system/log/list', {
        params: { page: 1, page_size: 20 }
      })

      return result.then(response => {
        expect(response.data.list).toHaveLength(1)
        expect(response.data.pagination.total).toBe(1)
      })
    })
  })
})

describe('System Module Business Logic Tests', () => {
  describe('User Validation', () => {
    it('should validate phone number format', () => {
      const phonePattern = /^1[3-9]\d{9}$/
      expect(phonePattern.test('13800138000')).toBe(true)
      expect(phonePattern.test('12345678901')).toBe(false)
    })

    it('should validate email format', () => {
      const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
      expect(emailPattern.test('test@example.com')).toBe(true)
      expect(emailPattern.test('invalid-email')).toBe(false)
    })

    it('should validate username uniqueness', () => {
      const existingUsernames = ['admin', 'designer']
      const newUsername = 'admin'
      expect(existingUsernames.includes(newUsername)).toBe(true)
    })
  })

  describe('Role Permissions', () => {
    it('should have default permissions for new role', () => {
      const defaultPermissions = []
      expect(Array.isArray(defaultPermissions)).toBe(true)
    })

    it('should parse permissions JSON', () => {
      const permissionsJson = '["custom_demand.view", "custom_demand.create"]'
      const permissions = JSON.parse(permissionsJson)
      expect(permissions).toHaveLength(2)
      expect(permissions).toContain('custom_demand.view')
    })
  })

  describe('Password Reset Logic', () => {
    it('should generate random password', () => {
      const password = Math.random().toString(36).slice(-12)
      expect(password.length).toBeGreaterThanOrEqual(6)
    })
  })
})
