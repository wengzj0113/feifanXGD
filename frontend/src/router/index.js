import { createRouter, createWebHistory } from 'vue-router'

// ---------------------------------------------------------------------------
// Token expiration helpers (shared with auth store)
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
  return Date.now() / 1000 >= exp - bufferSeconds
}

/** True if token is missing or expired. */
function isTokenInvalid() {
  const token = localStorage.getItem('token')
  if (!token) return true
  // Treat malformed or clearly invalid tokens as invalid
  if (isTokenExpiringSoon(token, 0)) return true
  return false
}

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/auth/Login.vue'),
    meta: { title: '登录', requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('@/layout/Layout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/Index.vue'),
        meta: { title: '仪表盘', requiresAuth: true }
      },
      {
        path: 'custom-demand',
        name: 'CustomDemand',
        component: () => import('@/views/custom-demand/List.vue'),
        meta: { title: '定制需求', requiresAuth: true }
      },
      {
        path: 'custom-demand/create',
        name: 'CustomDemandCreate',
        component: () => import('@/views/custom-demand/Create.vue'),
        meta: { title: '新建需求', requiresAuth: true }
      },
      {
        path: 'custom-demand/:id',
        name: 'CustomDemandDetail',
        component: () => import('@/views/custom-demand/Detail.vue'),
        meta: { title: '需求详情', requiresAuth: true }
      },
      {
        path: 'work-order',
        name: 'WorkOrder',
        component: () => import('@/views/work-order/List.vue'),
        meta: { title: '工单管理', requiresAuth: true }
      },
      {
        path: 'bom',
        name: 'Bom',
        component: () => import('@/views/bom/List.vue'),
        meta: { title: '物料BOM', requiresAuth: true }
      },
      {
        path: 'bom/:id',
        name: 'BomDetail',
        component: () => import('@/views/bom/Detail.vue'),
        meta: { title: 'BOM详情', requiresAuth: true }
      },
      {
        path: 'work-order/create',
        name: 'WorkOrderCreate',
        component: () => import('@/views/work-order/Create.vue'),
        meta: { title: '新建工单', requiresAuth: true }
      },
      {
        path: 'work-order/:id',
        name: 'WorkOrderDetail',
        component: () => import('@/views/work-order/Detail.vue'),
        meta: { title: '工单详情', requiresAuth: true }
      },
      {
        path: 'work-order/gantt',
        name: 'WorkOrderGantt',
        component: () => import('@/views/work-order-gantt/Index.vue'),
        meta: { title: '工单Gantt图', requiresAuth: true }
      },
      {
        path: 'process-template',
        name: 'ProcessTemplate',
        component: () => import('@/views/process-template/List.vue'),
        meta: { title: '工序模板管理', requiresAuth: true }
      },
      {
        path: 'process-template/edit/:id?',
        name: 'ProcessTemplateEdit',
        component: () => import('@/views/process-template/Edit.vue'),
        meta: { title: '工序模板编辑', requiresAuth: true }
      },
      {
        path: 'part',
        name: 'Part',
        component: () => import('@/views/part/List.vue'),
        meta: { title: '部件管理', requiresAuth: true }
      },
      {
        path: 'part/inventory',
        name: 'PartInventory',
        component: () => import('@/views/part/Inventory.vue'),
        meta: { title: '库存管理', requiresAuth: true }
      },
      {
        path: 'trace',
        name: 'Trace',
        component: () => import('@/views/trace/Index.vue'),
        meta: { title: '设备追溯', requiresAuth: true }
      },
      {
        path: 'debug',
        name: 'Debug',
        component: () => import('@/views/debug/Workflow.vue'),
        meta: { title: '调试记录', requiresAuth: true }
      },
      {
        path: 'debug/list',
        name: 'DebugList',
        component: () => import('@/views/debug/List.vue'),
        meta: { title: '调试列表', requiresAuth: true }
      },
      {
        path: 'debug/template',
        name: 'DebugTemplate',
        component: () => import('@/views/debug-template/List.vue'),
        meta: { title: '调试模板', requiresAuth: true }
      },
      {
        path: 'report',
        name: 'Report',
        component: () => import('@/views/report/Index.vue'),
        meta: { title: '报表中心', requiresAuth: true }
      },
      {
        path: 'system/user',
        name: 'SystemUser',
        component: () => import('@/views/system/User.vue'),
        meta: { title: '用户管理', requiresAuth: true, permission: 'system.manage' }
      },
      {
        path: 'system/role',
        name: 'SystemRole',
        component: () => import('@/views/system/Role.vue'),
        meta: { title: '角色管理', requiresAuth: true, permission: 'system.manage' }
      },
      {
        path: 'system/dict',
        name: 'SystemDict',
        component: () => import('@/views/system/Dict.vue'),
        meta: { title: '字典管理', requiresAuth: true, permission: 'system.manage' }
      },
      {
        path: 'system/log',
        name: 'SystemLog',
        component: () => import('@/views/system/Log.vue'),
        meta: { title: '操作日志', requiresAuth: true, permission: 'system.manage' }
      },
      {
        path: 'print-label/work-order',
        name: 'WorkOrderLabel',
        component: () => import('@/views/print-label/WorkOrderLabel.vue'),
        meta: { title: '工单标签打印', requiresAuth: true }
      },
      {
        path: 'print-label/part',
        name: 'PartLabel',
        component: () => import('@/views/print-label/PartLabel.vue'),
        meta: { title: '部件标签打印', requiresAuth: true }
      },
      {
        path: 'calibration',
        name: 'Calibration',
        component: () => import('@/views/calibration/List.vue'),
        meta: { title: '校验证书', requiresAuth: true }
      },
      {
        path: 'calibration/upload',
        name: 'CalibrationUpload',
        component: () => import('@/views/calibration/Upload.vue'),
        meta: { title: '上传证书', requiresAuth: true }
      },
      {
        path: 'design-file',
        name: 'DesignFile',
        component: () => import('@/views/design-file/List.vue'),
        meta: { title: '设计图纸', requiresAuth: true }
      },
      {
        path: 'exception',
        name: 'Exception',
        component: () => import('@/views/exception/List.vue'),
        meta: { title: '异常上报', requiresAuth: true }
      },
      {
        path: 'purchase/supplier',
        name: 'PurchaseSupplier',
        component: () => import('@/views/purchase/SupplierList.vue'),
        meta: { title: '供应商管理', requiresAuth: true }
      },
      {
        path: 'purchase/order',
        name: 'PurchaseOrder',
        component: () => import('@/views/purchase/OrderList.vue'),
        meta: { title: '采购订单', requiresAuth: true }
      },
      {
        path: 'purchase/order/create',
        name: 'PurchaseOrderCreate',
        component: () => import('@/views/purchase/OrderCreate.vue'),
        meta: { title: '新建采购订单', requiresAuth: true }
      },
      {
        path: 'kit-check',
        name: 'KitCheck',
        component: () => import('@/views/kit/Check.vue'),
        meta: { title: '齐套性检查', requiresAuth: true }
      },
      {
        path: 'quality',
        name: 'Quality',
        component: () => import('@/views/quality/List.vue'),
        meta: { title: '质量检验', requiresAuth: true }
      },
      {
        path: 'quality/statistics',
        name: 'QualityStatistics',
        component: () => import('@/views/quality/Statistics.vue'),
        meta: { title: '质量统计', requiresAuth: true }
      },
      {
        path: 'schedule',
        name: 'Schedule',
        component: () => import('@/views/schedule/Index.vue'),
        meta: { title: '排程看板', requiresAuth: true }
      },
      {
        path: 'notification',
        name: 'Notification',
        component: () => import('@/views/notification/Index.vue'),
        meta: { title: '通知中心', requiresAuth: true }
      },
      {
        path: 'approval',
        name: 'Approval',
        component: () => import('@/views/approval/List.vue'),
        meta: { title: '审批任务', requiresAuth: true }
      },
      {
        path: 'terminal',
        name: 'WorkerTerminal',
        component: () => import('@/views/work-order/WorkerTerminal.vue'),
        meta: { title: '工人终端', requiresAuth: false }
      },
      {
        path: 'display',
        name: 'Display',
        component: () => import('@/views/dashboard/Dashboard.vue'),
        meta: { title: '大屏看板', requiresAuth: false }
      },
      {
        path: 'piece-rate/config',
        name: 'PieceRateConfig',
        component: () => import('@/views/piece-rate/Config.vue'),
        meta: { title: '计件配置', requiresAuth: true }
      },
      {
        path: 'piece-rate/statistics',
        name: 'PieceRateStatistics',
        component: () => import('@/views/piece-rate/Statistics.vue'),
        meta: { title: '工资统计', requiresAuth: true }
      },
      {
        path: 'piece-rate/worker/:workerId?',
        name: 'PieceRateWorkerDetail',
        component: () => import('@/views/piece-rate/WorkerDetail.vue'),
        meta: { title: '工人工资明细', requiresAuth: true }
      },
      {
        path: 'equipment',
        name: 'Equipment',
        component: () => import('@/views/equipment/List.vue'),
        meta: { title: '设备台账', requiresAuth: true }
      },
      {
        path: 'equipment/:id',
        name: 'EquipmentDetail',
        component: () => import('@/views/equipment/Detail.vue'),
        meta: { title: '设备详情', requiresAuth: true }
      },
      {
        path: 'print-template',
        name: 'PrintTemplate',
        component: () => import('@/views/print-template/List.vue'),
        meta: { title: '打印模板', requiresAuth: true }
      },
      {
        path: 'print-label/batch',
        name: 'BatchPrint',
        component: () => import('@/views/print-label/BatchPrint.vue'),
        meta: { title: '批量打印', requiresAuth: true }
      },
      {
        path: 'oee',
        name: 'OEE',
        component: () => import('@/views/oee/Index.vue'),
        meta: { title: 'OEE看板', requiresAuth: true }
      },
      {
        path: 'barcode-scanner',
        name: 'BarcodeScanner',
        component: () => import('@/views/barcode-scanner/Index.vue'),
        meta: { title: '条码扫描', requiresAuth: true }
      },
      {
        path: 'andon',
        name: 'Andon',
        component: () => import('@/views/andon/Board.vue'),
        meta: { title: '安灯看板', requiresAuth: true }
      },
      {
        path: 'alert',
        name: 'Alert',
        component: () => import('@/views/alert/Index.vue'),
        meta: { title: '交期预警', requiresAuth: true }
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('@/views/profile/Index.vue'),
        meta: { title: '个人中心', requiresAuth: true }
      }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// Navigation guard — validates token + role permission
router.beforeEach((to, from, next) => {
  const isPublicRoute = to.meta.requiresAuth === false
  const token = localStorage.getItem('token')

  if (isPublicRoute) {
    // Public routes: if already logged in, go to dashboard
    if (to.path === '/login' && token && !isTokenInvalid()) {
      next('/')
    } else {
      next()
    }
    return
  }

  // Protected routes: require valid (non-expired) token
  if (isTokenInvalid()) {
    next('/login')
    return
  }

  // Role-based permission check (matches backend require_roles logic)
  const requiredPermission = to.meta.permission
  if (requiredPermission) {
    const rawRoleCode = localStorage.getItem('role_code') || ''
    const roleCode = rawRoleCode.toLowerCase()

    // Extract allowed roles from meta.permission (e.g. "system.manage" → admin only)
    const permissionAllowedRoles = {
      'system.manage': ['admin'],
      'purchase.manage': ['admin', 'purchase'],
      'finance.manage': ['admin', 'finance'],
      'equipment.manage': ['admin', 'equipment'],
    }
    const allowed = permissionAllowedRoles[requiredPermission]
    if (!allowed || !allowed.includes(roleCode)) {
      // Token valid but insufficient role — redirect to dashboard instead of blank
      next('/')
      return
    }
  }

  // Token exists, valid, and has required permission: allow navigation
  next()
})

export default router
