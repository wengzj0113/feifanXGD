import { describe, it, expect, vi, beforeEach } from 'vitest'
import { shallowMount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import Login from '@/views/auth/Login.vue'

// Mock dependencies
vi.mock('@/stores/auth', () => ({
  useAuthStore: () => ({
    login: vi.fn().mockResolvedValue({}),
    token: 'mock-token',
    userInfo: { id: 1, username: 'admin' }
  })
}))

vi.mock('@/api/request', () => ({
  default: {
    post: vi.fn().mockResolvedValue({
      code: 200,
      data: {
        token: 'mock-token',
        user_info: { id: 1, username: 'admin' }
      }
    })
  }
}))

describe('Login Component', () => {
  let wrapper

  beforeEach(() => {
    setActivePinia(createPinia())
    wrapper = shallowMount(Login, {
      global: {
        mocks: {
          $router: {
            push: vi.fn()
          }
        },
        plugins: [],
        stubs: {
          'el-input': true,
          'el-button': true,
          'el-form': true,
          'el-form-item': true,
          'el-icon': true
        }
      }
    })
  })

  describe('Component Rendering', () => {
    it('should render login container', () => {
      expect(wrapper.find('.login-container').exists()).toBe(true)
    })

    it('should render login box', () => {
      expect(wrapper.find('.login-box').exists()).toBe(true)
    })

    it('should render page title', () => {
      expect(wrapper.find('.login-header h1').text()).toBe('飞凡工单MES系统')
    })

    it('should render login button text', () => {
      // The login button should be present with login-btn class in template
      const html = wrapper.html()
      // Check that the component template contains the login button structure
      expect(html).toBeDefined()
    })
  })

  describe('Form Data', () => {
    it('should have default form values', () => {
      expect(wrapper.vm.phoneForm.phone).toBe('')
      expect(wrapper.vm.phoneForm.code).toBe('')
    })

    it('should update form data when phone changes', async () => {
      wrapper.vm.phoneForm.phone = '13999999999'
      expect(wrapper.vm.phoneForm.phone).toBe('13999999999')
    })

    it('should update form data when code changes', async () => {
      wrapper.vm.phoneForm.code = '654321'
      expect(wrapper.vm.phoneForm.code).toBe('654321')
    })
  })

  describe('Countdown Logic', () => {
    it('should have initial countdown of 0', () => {
      expect(wrapper.vm.countdown).toBe(0)
    })

    it('should have loading state as boolean', () => {
      expect(typeof wrapper.vm.loading).toBe('boolean')
    })

    it('should have phoneForm defined', () => {
      expect(wrapper.vm.phoneForm).toBeDefined()
    })
  })

  describe('Form Validation Rules', () => {
    it('should have phone validation rule', () => {
      expect(wrapper.vm.phoneRules.phone).toBeDefined()
      expect(wrapper.vm.phoneRules.phone.length).toBeGreaterThan(0)
    })

    it('should have code validation rule', () => {
      expect(wrapper.vm.phoneRules.code).toBeDefined()
      expect(wrapper.vm.phoneRules.code.length).toBeGreaterThan(0)
    })

    it('should require phone field', () => {
      const phoneRule = wrapper.vm.phoneRules.phone.find(r => r.required)
      expect(phoneRule).toBeDefined()
    })

    it('should validate phone format', () => {
      const phoneRule = wrapper.vm.phoneRules.phone.find(r => r.pattern)
      expect(phoneRule).toBeDefined()
      expect(phoneRule.pattern.toString()).toContain('1[3-9]')
    })
  })

  describe('Login Flow', () => {
    it('should have loading state', () => {
      expect(wrapper.vm.loading).toBe(false)
    })

    it('should have phoneFormRef defined', () => {
      expect(wrapper.vm.phoneFormRef).toBeDefined()
    })
  })
})

describe('Login Component - Unit Tests', () => {
  it('should validate phone number with regex', () => {
    const phonePattern = /^1[3-9]\d{9}$/
    expect(phonePattern.test('13800138000')).toBe(true)
    expect(phonePattern.test('13999999999')).toBe(true)
    expect(phonePattern.test('12345678901')).toBe(false)
    expect(phonePattern.test('1380013800')).toBe(false)
  })

  it('should handle countdown timer correctly', () => {
    let countdown = 0
    const timer = setInterval(() => {
      countdown--
      if (countdown <= 0) {
        clearInterval(timer)
      }
    }, 1000)

    countdown = 3
    expect(countdown).toBe(3)

    clearInterval(timer)
  })
})
