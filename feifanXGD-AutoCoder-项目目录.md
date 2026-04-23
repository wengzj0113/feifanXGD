# 锂电池非标设备自研小工单系统 - 项目目录

```
feifanxgd/
│
├── backend/                           # 后端项目 (Python FastAPI)
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                   # FastAPI 入口文件
│   │   ├── config.py                 # 配置管理
│   │   ├── database.py               # 数据库连接
│   │   ├── redis.py                  # Redis 连接
│   │   ├── api/                      # API 路由
│   │   │   ├── __init__.py
│   │   │   ├── auth.py               # 认证接口
│   │   │   ├── custom_demand.py      # 定制需求接口
│   │   │   ├── work_order.py         # 工单接口
│   │   │   ├── part.py               # 部件接口
│   │   │   ├── inventory.py           # 库存接口
│   │   │   ├── work_record.py         # 报工接口
│   │   │   ├── debug_record.py       # 调试接口
│   │   │   ├── trace.py              # 追溯接口
│   │   │   └── report.py             # 报表接口
│   │   ├── models/                   # SQLAlchemy 模型
│   │   │   ├── __init__.py
│   │   │   ├── user.py               # 用户模型
│   │   │   ├── custom_demand.py      # 定制需求模型
│   │   │   ├── work_order.py         # 工单模型
│   │   │   ├── part.py               # 部件模型
│   │   │   ├── inventory.py          # 库存模型
│   │   │   ├── work_record.py        # 报工模型
│   │   │   ├── debug_record.py       # 调试模型
│   │   │   ├── trace.py              # 追溯模型
│   │   │   ├── exception_report.py   # 异常上报表
│   │   │   ├── operation_log.py      # 操作日志
│   │   │   └── dict.py               # 数据字典
│   │   ├── schemas/                  # Pydantic 模型
│   │   │   ├── __init__.py
│   │   │   ├── common.py             # 通用响应模型
│   │   │   ├── auth.py               # 认证模型
│   │   │   ├── custom_demand.py      # 定制需求模型
│   │   │   ├── work_order.py         # 工单模型
│   │   │   ├── part.py               # 部件模型
│   │   │   └── debug_record.py       # 调试模型
│   │   ├── services/                  # 业务逻辑层
│   │   │   ├── __init__.py
│   │   │   ├── auth_service.py
│   │   │   ├── custom_demand_service.py
│   │   │   ├── work_order_service.py
│   │   │   └── code_generator_service.py
│   │   ├── core/                     # 核心配置
│   │   │   ├── __init__.py
│   │   │   ├── security.py           # JWT/密码安全
│   │   │   ├── exceptions.py         # 自定义异常
│   │   │   └── dependency.py         # 依赖注入
│   │   └── utils/                    # 工具函数
│   │       ├── __init__.py
│   │       └── code_generator.py      # 编码生成器
│   ├── tests/                        # 测试
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   ├── test_auth.py
│   │   └── test_custom_demand.py
│   ├── scripts/                      # 脚本
│   │   └── init_data.py              # 数据初始化脚本
│   ├── sql/                          # SQL 脚本
│   │   └── init.sql                  # 数据库初始化脚本
│   ├── requirements.txt              # Python 依赖
│   └── Dockerfile                    # Docker 配置
│
├── frontend/                          # 前端项目 (Vue3)
│   ├── src/
│   │   ├── api/                     # API 调用
│   │   │   ├── request.js           # Axios 封装
│   │   │   ├── auth.js              # 认证 API
│   │   │   ├── customDemand.js      # 定制需求 API
│   │   │   ├── workOrder.js         # 工单 API
│   │   │   ├── part.js               # 部件 API
│   │   │   └── debug.js             # 调试 API
│   │   ├── components/               # 公共组件
│   │   │   ├── Header.vue
│   │   │   ├── Sidebar.vue
│   │   │   └── Pagination.vue
│   │   ├── router/                   # 路由
│   │   │   └── index.js
│   │   ├── stores/                   # Pinia 状态管理
│   │   │   ├── auth.js
│   │   │   └── dict.js
│   │   ├── utils/                    # 工具函数
│   │   │   ├── index.js
│   │   │   └── const.js
│   │   ├── views/                    # 页面
│   │   │   ├── auth/Login.vue
│   │   │   ├── dashboard/Index.vue
│   │   │   ├── custom-demand/
│   │   │   │   ├── List.vue
│   │   │   │   ├── Create.vue
│   │   │   │   └── Detail.vue
│   │   │   ├── work-order/
│   │   │   │   ├── List.vue
│   │   │   │   ├── Create.vue
│   │   │   │   └── Detail.vue
│   │   │   ├── part/
│   │   │   │   ├── List.vue
│   │   │   │   └── Inventory.vue
│   │   │   ├── debug/
│   │   │   │   ├── List.vue
│   │   │   │   └── Record.vue
│   │   │   ├── trace/Index.vue
│   │   │   ├── report/Index.vue
│   │   │   └── system/
│   │   │       ├── User.vue
│   │   │       └── Dict.vue
│   │   ├── layout/                   # 布局
│   │   │   └── Layout.vue
│   │   ├── assets/                   # 静态资源
│   │   │   └── main.css
│   │   ├── App.vue
│   │   └── main.js
│   ├── public/
│   │   └── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── nginx.conf
│   └── .env.example
│
├── docker-compose.yml                 # Docker Compose 配置
├── README.md                          # 项目说明
└── feifanXGD-PRD.md                  # 产品需求文档
```

## 技术栈

| 层级 | 技术 | 说明 |
|------|------|------|
| **后端框架** | Python 3.10 + FastAPI | 高性能 API 框架 |
| **ORM** | SQLAlchemy 2.0 | 数据库 ORM |
| **数据库** | MySQL 8.0 | 主数据库 |
| **缓存** | Redis 6.x | 会话/数据缓存 |
| **前端框架** | Vue 3 + Vite | 组合式 API |
| **UI 库** | Element Plus | PC 端组件库 |
| **状态管理** | Pinia | Vue3 状态管理 |
| **图表** | ECharts | 数据可视化 |

## 核心模块

1. **认证模块** - JWT Token 鉴权
2. **定制需求** - 客户需求录入与管理
3. **工单管理** - 生产工单创建与跟踪
4. **部件管理** - 非标部件库存管理
5. **报工管理** - 组装报工与扫码
6. **调试闭环** - 调试记录与整改流程
7. **设备追溯** - 全链路追溯查询
8. **生产报表** - 统计数据与导出
