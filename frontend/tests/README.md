# 前端自动化测试指南

## 测试框架

- **测试运行器**: Vitest 1.2+
- **Vue组件测试**: @vue/test-utils 2.4+
- **DOM模拟**: jsdom 24+
- **覆盖率**: @vitest/coverage-v8

## 目录结构

```
tests/
├── setup.js              # 测试全局配置
├── mockData.js            # Mock数据
├── unit/                 # 单元测试
│   ├── auth.test.js      # 登录组件测试
│   ├── customDemand.test.js  # 定制需求模块测试
│   ├── workOrder.test.js     # 工单模块测试
│   ├── api.test.js          # API接口测试
│   ├── router.test.js       # 路由权限测试
│   ├── utils.test.js         # 工具函数测试
│   ├── dictStore.test.js     # 字典Store测试
│   └── authStore.test.js     # 认证Store测试
└── coverage/             # 覆盖率报告
```

## 运行测试

### 安装依赖

```bash
cd frontend
npm install
```

### 运行所有测试

```bash
npm test
```

### 运行单元测试

```bash
npm run test:unit
```

### 监听模式（开发时使用）

```bash
npm run test:watch
```

### 生成覆盖率报告

```bash
npm run test:coverage
```

### 查看HTML覆盖率报告

```bash
# 报告生成在 tests/coverage/index.html
start tests/coverage/index.html   # Windows
open tests/coverage/index.html    # macOS
```

### 图形化界面（可选）

```bash
npm run test:ui
```

## 测试模块说明

### 1. 组件渲染测试 (`auth.test.js`)

测试登录页面组件的渲染和交互：

- **渲染测试**: 验证页面标题、表单元素、按钮正确显示
- **表单校验测试**: 手机号格式验证、验证码必填验证
- **用户交互测试**: 输入框值更新、倒计时按钮状态、发送验证码逻辑

### 2. 页面功能测试 (`customDemand.test.js`)

测试定制需求管理模块：

- **列表页测试** (`CustomDemandList`)
  - 页面渲染验证
  - 数据加载和分页
  - 搜索筛选功能
  - 导航跳转

- **创建页测试** (`CustomDemandCreate`)
  - 表单字段验证
  - 必填项校验
  - 提交表单

- **详情页测试** (`CustomDemandDetail`)
  - 数据加载
  - 状态更新按钮
  - 关联工单显示

### 3. 工单模块测试 (`workOrder.test.js`)

测试工单管理模块：

- **列表页测试**
  - 工单数据加载
  - 下发工单功能

- **详情页测试**
  - 工序进度展示
  - 工序状态更新

### 4. API接口测试 (`api.test.js`)

使用Mock数据测试API模块：

- **认证接口**: 登录、获取用户信息、Token刷新
- **定制需求接口**: 创建、列表、详情、状态更新
- **工单接口**: 列表、详情、下发、扫码
- **报表接口**: 生产进度、调试合格率

### 5. 路由权限测试 (`router.test.js`)

测试路由守卫和权限控制：

- **路由导航**: 页面跳转
- **认证守卫**: 登录状态检查、未登录重定向
- **元数据验证**: 路由meta信息检查
- **动态路由**: 参数化路由匹配

### 6. 工具函数测试 (`utils.test.js`)

测试公共工具函数：

- 日期格式化函数
- 日期解析函数
- 过期检查函数
- 日期差计算

### 7. Store状态管理测试

- **字典Store** (`dictStore.test.js`): 状态映射和转换
- **认证Store** (`authStore.test.js`): 登录、登出、Token管理

## Mock数据

`mockData.js` 提供完整的Mock数据用于测试：

```javascript
mockLoginResponse       // 登录响应
mockUserInfo            // 用户信息
mockCustomDemandList    // 定制需求列表
mockWorkOrderList       // 工单列表
mockProductionReport    // 生产报表
mockDebugReport         // 调试报表
```

## 编写新测试

### 示例：测试新组件

```javascript
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import MyComponent from '@/views/MyComponent.vue'

describe('MyComponent', () => {
  let wrapper

  beforeEach(() => {
    wrapper = mount(MyComponent, {
      global: {
        stubs: {
          'el-button': { template: '<button><slot /></button>' }
        }
      }
    })
  })

  it('should render correctly', () => {
    expect(wrapper.find('.page-title').text()).toBe('组件标题')
  })

  it('should handle click event', async () => {
    const button = wrapper.find('button')
    await button.trigger('click')
    expect(wrapper.vm.clicked).toBe(true)
  })
})
```

### 示例：Mock API调用

```javascript
vi.mock('@/api/myApi', () => ({
  myApi: {
    getData: vi.fn().mockResolvedValue(mockData),
    saveData: vi.fn().mockResolvedValue({ success: true })
  }
}))
```

## 覆盖率要求

| 模块 | 覆盖率目标 |
|------|-----------|
| API模块 | 80%+ |
| Store | 80%+ |
| 工具函数 | 90%+ |
| 组件 | 60%+ |

## 持续集成

在 CI 环境中运行测试：

```bash
npm ci
npm run test:coverage
```

## 常见问题

### 测试失败：找不到模块

确保 `vite.config.js` 正确配置了 `@` 别名：

```javascript
resolve: {
  alias: {
    '@': path.resolve(__dirname, './src')
  }
}
```

### Element Plus 组件测试失败

使用 stub 替代实际组件：

```javascript
stubs: {
  'el-button': { template: '<button><slot /></button>' },
  'el-table': { template: '<table><slot /></table>' }
}
```

### 异步测试超时

增加测试超时时间：

```javascript
// vitest.config.js
test: {
  timeout: 10000
}
```
