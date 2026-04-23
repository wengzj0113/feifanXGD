import { vi } from 'vitest'
import { config } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'

// Global test setup
global.beforeEach(() => {
  setActivePinia(createPinia())
})

// Element Plus mock
vi.mock('element-plus', async () => {
  const actual = await vi.importActual('element-plus')
  return {
    ...actual,
    ElMessage: {
      success: vi.fn(),
      error: vi.fn(),
      warning: vi.fn(),
      info: vi.fn()
    }
  }
})

// Router mock
const mockRouter = {
  push: vi.fn(),
  replace: vi.fn(),
  back: vi.fn(),
  go: vi.fn()
}

vi.stubGlobal('useRouter', () => mockRouter)
vi.stubGlobal('useRoute', () => ({
  params: {},
  query: {},
  path: '/'
}))
vi.stubGlobal('useRoute', () => ({
  params: {},
  query: {},
  path: '/',
  meta: {}
}))

// localStorage mock
const localStorageMock = {
  getItem: vi.fn(),
  setItem: vi.fn(),
  removeItem: vi.fn(),
  clear: vi.fn()
}
vi.stubGlobal('localStorage', localStorageMock)

// window.location mock
const locationMock = {
  href: '',
  pathname: '/',
  search: '',
  hash: ''
}
vi.stubGlobal('window', {
  ...window,
  location: locationMock
})

// Config Vue Test Utils
config.global.stubs = {
  'el-input': { template: '<input />' },
  'el-button': { template: '<button><slot /></button>' },
  'el-form': { template: '<form><slot /></form>' },
  'el-form-item': { template: '<div><slot /></div>' },
  'el-select': { template: '<select><slot /></select>' },
  'el-option': { template: '<option><slot /></option>' },
  'el-table': { template: '<table><slot /></table>' },
  'el-table-column': { template: '<td><slot /></td>' },
  'el-card': { template: '<div><slot /></div>' },
  'el-pagination': { template: '<nav><slot /></nav>' },
  'el-tag': { template: '<span><slot /></span>' },
  'el-dialog': { template: '<div><slot /></div>' },
  'el-steps': { template: '<div><slot /></div>' },
  'el-step': { template: '<div><slot /></div>' },
  'el-form': { template: '<form @submit.prevent><slot /></form>' }
}

export { mockRouter }
