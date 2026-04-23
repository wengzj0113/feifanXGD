# 飞凡工单MES系统测试指南

> 本文档说明如何运行项目的测试套件

---

## 一、后端测试 (Python/pytest)

### 1.1 环境准备

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 验证 pytest 安装
pytest --version
```

### 1.2 运行测试

```bash
# 运行所有测试
pytest

# 运行带详细输出
pytest -v

# 运行带覆盖率报告
pytest --cov=app --cov-report=term-missing --cov-report=html

# 只运行特定测试
pytest tests/test_auth.py

# 运行特定测试类
pytest tests/test_auth.py::TestPasswordHashing

# 运行特定测试方法
pytest tests/test_auth.py::TestPasswordHashing::test_password_hash_is_different_from_plain
```

### 1.3 测试标记

```bash
# 运行所有单元测试
pytest -m unit

# 运行所有集成测试
pytest -m integration

# 跳过慢速测试
pytest -m "not slow"
```

### 1.4 测试配置

测试配置文件: `pytest.ini`

```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
asyncio_mode = auto
addopts = -v --tb=short --strict-markers
markers =
    unit: Unit tests
    integration: Integration tests
    e2e: End-to-end tests
    slow: Slow running tests
```

### 1.5 测试文件说明

| 文件 | 说明 |
|------|------|
| `conftest.py` | pytest 配置和 fixtures |
| `test_auth.py` | 认证模块测试（JWT、密码验证、登录） |
| `test_custom_demand.py` | 定制需求测试（CRUD、列表、详情） |
| `test_work_order.py` | 工单管理测试（创建、下发、状态更新） |
| `test_part.py` | 部件管理测试 |
| `test_bom.py` | BOM 管理测试 |
| `test_process_template.py` | 工序模板测试 |
| `test_quality.py` | 质量管理测试 |
| `test_notification.py` | 通知管理测试 |
| `test_approval.py` | 审批管理测试 |
| `test_schedule.py` | 排程管理测试 |
| `test_system.py` | 系统管理测试 |
| `test_common_services.py` | 公共服务测试（编码生成、日期处理） |

---

## 二、前端测试 (JavaScript/vitest)

### 2.1 环境准备

```bash
cd frontend

# 安装依赖
npm install

# 验证 vitest 安装
npx vitest --version
```

### 2.2 运行测试

```bash
# 运行所有测试
npm run test

# 运行单元测试
npm run test:unit

# 运行带覆盖率报告
npm run test:coverage

# 运行测试并监视文件变化
npm run test:watch

# 运行测试并使用 UI 界面
npm run test:ui

# 运行特定文件
npx vitest run tests/unit/utils.test.js
```

### 2.3 测试文件说明

| 文件 | 说明 |
|------|------|
| `setup.js` | 测试设置和全局 mocks |
| `mockData.js` | Mock 数据 |
| `unit/utils.test.js` | 工具函数测试（日期格式化、常量） |
| `unit/api.test.js` | API 模块测试 |
| `unit/auth.test.js` | 认证测试 |
| `unit/authStore.test.js` | Auth Store 测试 |
| `unit/customDemand.test.js` | 定制需求测试 |
| `unit/dictStore.test.js` | 字典 Store 测试 |
| `unit/workOrder.test.js` | 工单管理测试 |
| `unit/router.test.js` | 路由测试 |
| `unit/barcode.test.js` | 条码工具测试 |
| `unit/useLoading.test.js` | Loading Hook 测试 |
| `unit/usePagination.test.js` | 分页 Hook 测试 |

---

## 三、测试覆盖率

### 3.1 后端覆盖率目标

```
模块                 目标覆盖率  关键测试
──────────────────────────────────────────
core/               90%+      异常、依赖、安全
services/           85%+      业务逻辑、编码生成
api/                80%+      端点、验证
models/             85%+      CRUD 操作
```

### 3.2 前端覆盖率目标

```
模块                 目标覆盖率  关键测试
──────────────────────────────────────────
utils/              95%+      日期、条码工具
stores/             85%+      状态管理
api/                90%+      请求封装
composables/        85%+      Hook 逻辑
views/              60%+      组件渲染
```

---

## 四、测试最佳实践

### 4.1 测试命名

```python
# 后端 (pytest)
class TestWorkOrderService:
    def test_create_work_order_generates_unique_wo_code(self):
        """创建工单应生成唯一工单编号"""
        ...

    def test_create_work_order_raises_not_found_when_demand_not_exists(self):
        """当需求不存在时创建工单应抛出 NotFoundException"""
        ...
```

```javascript
// 前端 (vitest)
describe('WorkOrderService', () => {
  it('should generate unique wo code', () => {
    // ...
  })

  it('should throw error when demand not found', async () => {
    // ...
  })
})
```

### 4.2 测试结构 (AAA 模式)

```python
# Arrange - 准备测试数据
# Act - 执行被测操作
# Assert - 验证结果

def test_create_work_order_success(self):
    # Arrange
    db = TestSessionLocal()
    user = create_test_user(db)

    # Act
    result = WorkOrderService.create(db, {
        'demand_id': 1,
        'device_type': 'formation_cycling',
        'quantity': 1
    }, user.id)

    # Assert
    assert result.id is not None
    assert result.wo_code.startswith('WO')
```

### 4.3 边界测试

```python
def test_create_work_order_with_zero_quantity(self):
    """数量为0的工单应被拒绝"""
    with pytest.raises(BadRequestException):
        WorkOrderService.create(db, {'quantity': 0}, user_id)

def test_create_work_order_with_negative_quantity(self):
    """负数数量的工单应被拒绝"""
    with pytest.raises(BadRequestException):
        WorkOrderService.create(db, {'quantity': -1}, user_id)

def test_create_work_order_with_huge_quantity(self):
    """超大数量工单可能需要特殊处理或分批创建"""
    with pytest.raises(ValidationException):
        WorkOrderService.create(db, {'quantity': 1000000}, user_id)
```

### 4.4 异常测试

```python
def test_unauthorized_access_raises_401(self, client):
    """未认证请求应返回 401"""
    response = client.get("/api/workOrder/list")
    assert response.status_code == 401

def test_invalid_token_raises_401(self, client):
    """无效 token 应返回 401"""
    response = client.get(
        "/api/workOrder/list",
        headers={"Authorization": "Bearer invalid-token"}
    )
    assert response.status_code == 401
```

---

## 五、持续集成

### 5.1 GitHub Actions (示例)

```yaml
# .github/workflows/test.yml
name: Test

on: [push, pull_request]

jobs:
  backend-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: pip install -r backend/requirements.txt
      - name: Run tests
        run: pytest backend/tests --cov=app --cov-report=xml

  frontend-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '18'
      - name: Install dependencies
        run: npm ci
      - name: Run tests
        run: npm run test:coverage
```

---

## 六、故障排查

### 6.1 后端测试常见问题

**问题**: `ModuleNotFoundError: No module named 'app'`
**解决**: 确保在 backend 目录下运行，或设置 PYTHONPATH

```bash
export PYTHONPATH=/path/to/backend
pytest
```

**问题**: `Database is locked`
**解决**: SQLite 并发问题，使用独立的测试数据库

**问题**: `RuntimeError: Event loop is closed`
**解决**: pytest-asyncio 配置问题，确保 `asyncio_mode = auto`

### 6.2 前端测试常见问题

**问题**: `Cannot find module '@/utils'`
**解决**: 确保 vite.config.js 中别名配置正确

**问题**: `element-plus not defined`
**解决**: 检查 setup.js 中的 Element Plus mock

**问题**: 测试超时
**解决**: 增加 testTimeout 配置

---

## 七、测试报告

### 7.1 查看 HTML 覆盖率报告

```bash
# 后端
cd backend
pytest --cov=app --cov-report=html
# 打开 htmlcov/index.html

# 前端
cd frontend
npm run test:coverage
# 打开 tests/coverage/index.html
```

### 7.2 测试输出示例

```
=============================================================
platform darwin -- Python 3.11.0, pytest-8.0.0
collected 150 items

tests/test_auth.py::TestPasswordHashing::test_password_hash_is_different_from_plain PASSED
tests/test_auth.py::TestPasswordHashing::test_same_password_produces_different_hashes PASSED
tests/test_auth.py::TestJWTTokenCreation::test_create_access_token_returns_string PASSED
...

=============================================================
TOTAL                                      150 passed in 2.35s
=============================================================
```

---

> 文档更新时间: 2026-04-22