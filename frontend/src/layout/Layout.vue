<template>
  <el-container class="layout-container">
    <!-- Header -->
    <el-header class="layout-header">
      <div class="header-left">
        <el-button
          text
          class="collapse-btn"
          @click="toggleCollapse"
          :title="isCollapsed ? '展开菜单' : '收起菜单'"
        >
          <el-icon size="18">
            <Fold v-if="!isCollapsed" />
            <Expand v-else />
          </el-icon>
        </el-button>
        <span class="logo">飞凡工单MES</span>
      </div>
      <div class="header-right">
        <el-button text class="scan-btn" @click="router.push('/barcode-scanner')" title="条码扫描">
          <el-icon size="18"><FullScreen /></el-icon>
        </el-button>
        <el-dropdown trigger="click" @visible-change="(v) => v && fetchBadgeCounts()">
          <span class="user-info">
            <el-icon><User /></el-icon>
            {{ userInfo?.real_name || '用户' }}
          </span>
          <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item @click="router.push('/profile')">个人中心</el-dropdown-item>
              <el-dropdown-item @click="authStore.logout()" divided>退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
        </el-dropdown>
      </div>
    </el-header>

    <el-container class="layout-body">
      <!-- Sidebar -->
      <el-aside
        width="200px"
        class="layout-sidebar"
        :style="{ width: isCollapsed ? '64px' : '200px' }"
      >
        <el-menu
          :default-active="activeMenu"
          :collapse="isCollapsed"
          :collapse-transition="true"
          router
          class="sidebar-menu"
        >
          <!-- ========== A组：核心（默认展开）========== -->
          <el-menu-item index="/dashboard">
            <el-icon><Odometer /></el-icon>
            <template #title>仪表盘</template>
          </el-menu-item>

          <el-menu-item index="/custom-demand">
            <el-icon><Document /></el-icon>
            <template #title>定制需求</template>
          </el-menu-item>

          <el-sub-menu index="workorder">
            <template #title>
              <el-icon><List /></el-icon>
              <span>工单管理</span>
            </template>
            <el-menu-item index="/work-order">工单列表</el-menu-item>
            <el-menu-item index="/work-order/gantt">Gantt图</el-menu-item>
            <el-menu-item index="/bom">物料BOM</el-menu-item>
          </el-sub-menu>

          <el-menu-item index="/trace">
            <el-icon><Search /></el-icon>
            <template #title>设备追溯</template>
          </el-menu-item>

          <!-- ========== B组：生产执行（默认折叠）========== -->
          <el-sub-menu index="production-exec" :popper-class="isCollapsed ? 'hide-popper-title' : ''">
            <template #title>
              <el-icon><Setting /></el-icon>
              <span class="group-label">生产执行</span>
            </template>
            <el-menu-item index="/debug">
              <el-badge :value="badgeCounts.debug" :hidden="!badgeCounts.debug" class="badge-item">
                调试管理
              </el-badge>
            </el-menu-item>
            <el-menu-item index="/quality">
              <el-badge :value="badgeCounts.quality" :hidden="!badgeCounts.quality" class="badge-item">
                质量检验
              </el-badge>
            </el-menu-item>
            <el-menu-item index="/kit-check">
              <el-badge :value="badgeCounts.kit" :hidden="!badgeCounts.kit" class="badge-item">
                齐套性检查
              </el-badge>
            </el-menu-item>
            <el-menu-item index="/schedule">排程看板</el-menu-item>
            <el-menu-item index="/terminal">工人终端</el-menu-item>
            <el-menu-item index="/oee">OEE看板</el-menu-item>
            <el-menu-item index="/andon">安灯看板</el-menu-item>
            <el-menu-item index="/alert">交期预警</el-menu-item>
          </el-sub-menu>

          <!-- ========== C组：辅助功能（默认折叠）========== -->
          <el-sub-menu index="auxiliary">
            <template #title>
              <el-icon><Printer /></el-icon>
              <span class="group-label">辅助工具</span>
            </template>
            <el-menu-item index="/report">报表中心</el-menu-item>
            <el-menu-item index="/print-label/work-order">工单标签打印</el-menu-item>
            <el-menu-item index="/print-label/part">部件标签打印</el-menu-item>
            <el-menu-item index="/print-label/batch">批量打印</el-menu-item>
            <el-menu-item index="/design-file">设计图纸</el-menu-item>
            <el-menu-item index="/calibration">校验证书</el-menu-item>
            <el-menu-item index="/barcode-scanner">条码扫描</el-menu-item>
          </el-sub-menu>

          <!-- ========== D组：系统管理（仅管理员）========== -->
          <el-sub-menu
            v-if="isAdmin || hasPermission('purchase') || hasPermission('finance')"
            index="system-main"
          >
            <template #title>
              <el-icon><Tools /></el-icon>
              <span class="group-label">系统</span>
            </template>

            <!-- 审批/异常 对所有人可见但带徽章 -->
            <el-menu-item index="/approval">
              <el-badge :value="badgeCounts.approval" :hidden="!badgeCounts.approval" class="badge-item">
                审批任务
              </el-badge>
            </el-menu-item>
            <el-menu-item index="/exception">
              <el-badge :value="badgeCounts.exception" :hidden="!badgeCounts.exception" class="badge-item">
                异常上报
              </el-badge>
            </el-menu-item>
            <el-menu-item index="/notification">通知中心</el-menu-item>

            <!-- 仅管理员可见 -->
            <el-menu-item v-if="isAdmin" index="/equipment">设备管理</el-menu-item>

            <el-sub-menu v-if="isAdmin || hasPermission('purchase')" index="purchase-sub">
              <template #title>采购管理</template>
              <el-menu-item index="/purchase/supplier">供应商管理</el-menu-item>
              <el-menu-item index="/purchase/order">采购订单</el-menu-item>
            </el-sub-menu>

            <el-sub-menu v-if="isAdmin || hasPermission('finance')" index="wage-sub">
              <template #title>工资管理</template>
              <el-menu-item index="/piece-rate/config">计件配置</el-menu-item>
              <el-menu-item index="/piece-rate/statistics">工资统计</el-menu-item>
            </el-sub-menu>

            <!-- 仅管理员可见 -->
            <el-sub-menu v-if="isAdmin" index="system-sub">
              <template #title>系统管理</template>
              <el-menu-item index="/system/user">用户管理</el-menu-item>
              <el-menu-item index="/system/role">角色管理</el-menu-item>
              <el-menu-item index="/process-template">工序模板</el-menu-item>
              <el-menu-item index="/system/dict">字典管理</el-menu-item>
              <el-menu-item index="/system/log">操作日志</el-menu-item>
            </el-sub-menu>
          </el-sub-menu>

          <!-- 设备管理（独立入口，非管理员也可见） -->
          <el-menu-item v-if="!isAdmin && hasPermission('equipment')" index="/equipment">
            <el-icon><Tools /></el-icon>
            <template #title>设备管理</template>
          </el-menu-item>

          <!-- 大屏看板 -->
          <el-menu-item index="/display">
            <el-icon><Monitor /></el-icon>
            <template #title>大屏看板</template>
          </el-menu-item>
        </el-menu>
      </el-aside>

      <!-- Main -->
      <el-main class="layout-main">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { storeToRefs } from 'pinia'
import request from '@/api/request'
import {
  User, Odometer, Document, List, Search, Setting, Printer, Tools,
  FullScreen, Monitor, Fold, Expand
} from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const { userInfo } = storeToRefs(authStore)

// ===== 折叠状态 =====
const isCollapsed = ref(false)
const toggleCollapse = () => {
  isCollapsed.value = !isCollapsed.value
}

// ===== 活跃菜单 =====
const activeMenu = computed(() => route?.path ?? '/')

// ===== 角色权限 =====
const isAdmin = computed(() => userInfo.value?.role_code === 'admin')

// 权限检查：传入需要的角色列表
const hasPermission = (perm) => {
  const code = userInfo.value?.role_code
  if (!code) return false
  if (code === 'admin') return true
  const permMap = {
    purchase: ['admin', 'purchase'],
    finance: ['admin', 'finance'],
    equipment: ['admin', 'equipment'],
  }
  return permMap[perm]?.includes(code) || false
}

// ===== 待办徽章 =====
const badgeCounts = ref({
  approval: 0,
  exception: 0,
  debug: 0,
  quality: 0,
  kit: 0,
})

const fetchBadgeCounts = async () => {
  try {
    // 并发请求各模块待办数 — 不手动设置 Authorization 头，
    // 让 request 拦截器自动从 localStorage 读取最新 token
    const [approvalRes, exceptionRes] = await Promise.allSettled([
      request.get('/approval/count'),
      request.get('/exception/count'),
    ])

    if (approvalRes.status === 'fulfilled') {
      badgeCounts.value.approval = approvalRes.value?.data || 0
    }
    if (exceptionRes.status === 'fulfilled') {
      badgeCounts.value.exception = exceptionRes.value?.data || 0
    }
  } catch (e) {
    // 徽章接口失败不影响主流程，静默处理
  }
}

// ===== 退出登录 =====
const handleCommand = (command) => {
  switch (command) {
    case 'logout':
      // authStore.logout() 使用 window.location.href 重定向，
      // 不要再用 router.push，否则会触发 beforeEach 导致状态混乱
      authStore.logout()
      break
    case 'profile':
      router.push('/profile')
      break
  }
}

onMounted(async () => {
  if (!userInfo.value) {
    await authStore.getUserInfo()
  }
  fetchBadgeCounts()
})
</script>

<style scoped>
.layout-container {
  height: 100%;
}

.layout-body {
  flex: 1;
  min-height: 0;
  overflow: hidden;
}

.layout-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background-color: #fff;
  border-bottom: 1px solid #e6e6e6;
  padding: 0 16px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.collapse-btn,
.scan-btn {
  color: #666;
  padding: 4px;
}

.collapse-btn:hover,
.scan-btn:hover {
  color: #1890ff;
}

.header-left .logo {
  font-size: 18px;
  font-weight: 600;
  color: #1890ff;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 6px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 4px;
}

.user-info:hover {
  background-color: #f5f7fa;
}

.layout-sidebar {
  background-color: #f5f7fa;
  border-right: 1px solid #e6e6e6;
  overflow-y: auto;
  overflow-x: hidden;
  transition: width 0.3s ease;
  scrollbar-width: thin;
}

.sidebar-menu {
  border-right: none;
  background-color: transparent;
}

.sidebar-menu:not(.el-menu--collapse) {
  width: 200px;
}

/* 分组标题样式 */
.group-label {
  font-size: 12px;
  color: #999;
  font-weight: 500;
  letter-spacing: 0.5px;
}

/* 折叠时隐藏文字 */
.el-menu--collapse .group-label,
.el-menu--collapse .el-sub-menu__title span {
  display: none;
}

/* 徽章样式 */
.badge-item {
  line-height: normal;
}

:deep(.el-badge__content) {
  top: -2px;
  right: -2px;
}

/* 菜单高亮 */
:deep(.el-menu-item.is-active) {
  color: #1890ff;
  background-color: #e6f7ff;
}

:deep(.el-menu-item:hover) {
  background-color: #f0f9eb;
}

:deep(.el-sub-menu__title:hover) {
  background-color: #f0f9eb;
}

/* 子菜单高亮 */
:deep(.el-menu-item.is-active) {
  border-left: 3px solid #1890ff;
}

.layout-main {
  background-color: #f5f7fa;
  padding: 16px;
  overflow-y: auto;
}

/* 隐藏折叠子菜单的popper标题 */
.hide-popper-title .el-popper__title {
  display: none;
}
</style>
