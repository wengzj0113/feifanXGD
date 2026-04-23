# FeifanXGD - 非标设备 MES 系统

专为锂电池非标设备生产商设计的轻量级制造执行系统(MES)，覆盖需求管理、工单工序、部件库存、报工调试、设备追溯等核心场景。

## 技术栈

| 层级 | 技术 | 版本 |
|------|------|------|
| 后端框架 | Python + FastAPI | 3.10 / 0.109+ |
| ORM | SQLAlchemy | 2.0+ |
| 数据库 | MySQL | 8.0 |
| 缓存 | Redis | 6.x / 7.x |
| 前端框架 | Vue 3 + Vite | 4.x |
| UI 组件库 | Element Plus | 2.x |
| 状态管理 | Pinia | 2.x |
| 图表 | ECharts | 5.x |
| 容器化 | Docker + Compose | 24.x |

## 项目结构

```
feifanXGD/
├── backend/                        # 后端服务
│   ├── app/
│   │   ├── api/                   # API 路由 (30+ 模块)
│   │   ├── models/                # 数据模型 (25+ 张表)
│   │   ├── schemas/               # Pydantic 模式
│   │   ├── services/              # 业务逻辑
│   │   ├── core/                  # 安全、依赖、异常
│   │   ├── api_utils/             # 通用工具
│   │   ├── database.py            # 数据库连接
│   │   ├── config.py              # 配置管理
│   │   └── main.py                # FastAPI 入口
│   ├── tests/                     # 后端测试
│   ├── sql/                       # 初始化 SQL
│   ├── scripts/                   # 运维脚本
│   └── requirements.txt
├── frontend/                       # 前端应用
│   ├── src/
│   │   ├── api/                   # API 调用层
│   │   ├── views/                 # 页面组件 (30+ 页面)
│   │   ├── components/            # 公共组件
│   │   ├── router/                # 路由配置
│   │   ├── stores/                # Pinia 状态
│   │   ├── composables/           # 组合式函数
│   │   ├── layout/                # 布局组件
│   │   └── utils/                 # 工具函数
│   ├── tests/                     # 前端测试 (Vitest)
│   └── package.json
├── miniprogram/                    # 微信小程序 (扫码报工)
├── docker-compose.yml              # 一键部署编排
├── doc/                            # 项目文档
└── README.md
```

## 快速启动

### Docker 部署 (推荐)

```bash
# 启动全部服务
docker-compose up -d

# 查看状态
docker-compose ps

# 查看后端日志
docker-compose logs -f backend
```

服务映射：MySQL `3307` / Redis `6380` / 后端 `8001` / 前端 `8080`

### 本地开发

**后端**

```bash
cd backend
pip install -r requirements.txt
mysql -u root -p < sql/init.sql        # 初始化数据库
uvicorn app.main:app --reload --port 8000
```

**前端**

```bash
cd frontend
npm install
npm run dev
```

### 访问地址

| 服务 | 地址 |
|------|------|
| 前端应用 | http://localhost:3000 |
| 后端 API | http://localhost:8000 |
| Swagger 文档 | http://localhost:8000/docs |
| 健康检查 | http://localhost:8000/health |

## 功能模块

### 核心业务

| 模块 | 说明 |
|------|------|
| 定制需求管理 | 客户需求录入、编号自动生成、状态流转 (待设计→设计完成→已下单) |
| 工单与工序管理 | 9 步标准工序模板 (设计→采购→加工→组装→初调→老化→精调→校验→出厂) |
| 部件管理 | 非标部件注册、编号、入库出库、齐套性检查、安全库存预警 |
| 报工管理 | 扫码报工 (开工/完工/不良)、不良原因记录 |
| 调试闭环 | 初调/老化/精调/校验记录、调试参数模板、不合格触发整改 |
| 设备追溯 | 序列号查询、全链路生产记录、追溯报告导出 |

### 扩展功能

| 模块 | 说明 |
|------|------|
| BOM 管理 | 物料清单维护与关联 |
| 采购管理 | 采购计划与跟踪 |
| 质量管理 | 质检流程与统计 |
| 设备管理 | 设备台账与 OEE 分析 |
| 排产计划 | 甘特图排产调度 |
| 审批流程 | 多级审批与通知 |
| 报表中心 | 生产进度、调试合格率、需求交付、库存预警 |
| 打印模板 | 标签/报告模板管理 |
| 计件工资 | 员工计件统计 |
| ANDON 异常呼叫 | 现场异常实时报警 |

## API 接口

后端提供 RESTful API，启动后访问 `/docs` 查看完整 Swagger 文档。

主要模块路由 (`/api/...`)：

- `auth` — 登录、Token 刷新、用户信息
- `customDemand` — 定制需求 CRUD
- `workOrder` — 工单创建、下发、工序状态更新、扫码查询
- `part` — 部件管理
- `inventory` — 入库、出库、齐套检查
- `debugRecord` — 调试记录提交与复调
- `workRecord` — 报工提交与查询
- `trace` — 设备追溯与报告导出
- `report` — 各类统计报表
- `bom` / `purchase` / `quality` / `equipment` / `schedule` / `approval` / `andon` ...

## 测试

```bash
# 后端
cd backend
pytest tests/ -v
pytest tests/ --cov=app --cov-report=html

# 前端
cd frontend
npm run test
npm run test:coverage
```

## 默认账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | admin | admin123 |

## 许可证

MIT License
