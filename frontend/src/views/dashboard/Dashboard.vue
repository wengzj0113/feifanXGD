<template>
  <div class="dashboard-container" :class="{ 'dark-mode': isDarkMode }">
    <!-- 顶部标题栏 -->
    <header class="dashboard-header">
      <div class="header-left">
        <span class="time">{{ currentTime }}</span>
      </div>
      <h1 class="title">飞凡工单MES系统 - 生产监控大屏</h1>
      <div class="header-right">
        <span class="date">{{ currentDate }}</span>
      </div>
    </header>

    <!-- 主要内容区 -->
    <div class="dashboard-body">
      <!-- 左侧统计面板 -->
      <aside class="left-panel">
        <!-- 今日生产概览 -->
        <div class="panel-card">
          <div class="card-header">
            <span class="card-title">今日生产概览</span>
          </div>
          <div class="card-body">
            <div class="stat-grid">
              <div class="stat-item primary">
                <div class="stat-value">{{ stats.todayProduction }}</div>
                <div class="stat-label">今日生产</div>
              </div>
              <div class="stat-item success">
                <div class="stat-value">{{ stats.todayCompleted }}</div>
                <div class="stat-label">今日完成</div>
              </div>
              <div class="stat-item warning">
                <div class="stat-value">{{ stats.todayPending }}</div>
                <div class="stat-label">待处理</div>
              </div>
              <div class="stat-item danger">
                <div class="stat-value">{{ stats.todayException }}</div>
                <div class="stat-label">异常数</div>
              </div>
            </div>
          </div>
        </div>

        <!-- 工单状态分布 -->
        <div class="panel-card">
          <div class="card-header">
            <span class="card-title">工单状态分布</span>
          </div>
          <div class="card-body">
            <div class="status-list">
              <div class="status-item" v-for="item in workOrderStats" :key="item.status">
                <div class="status-info">
                  <span class="status-dot" :style="{ background: item.color }"></span>
                  <span class="status-name">{{ item.name }}</span>
                </div>
                <div class="status-value">{{ item.count }}</div>
              </div>
            </div>
            <div class="progress-bar">
              <div
                v-for="item in workOrderStats"
                :key="item.status"
                class="progress-segment"
                :style="{ width: item.percentage + '%', background: item.color }"
              ></div>
            </div>
          </div>
        </div>

        <!-- 设备运行状态 -->
        <div class="panel-card">
          <div class="card-header">
            <span class="card-title">设备运行状态</span>
          </div>
          <div class="card-body">
            <div class="equipment-stats">
              <div class="equipment-item running">
                <div class="eq-icon">
                  <el-icon><CircleCheck /></el-icon>
                </div>
                <div class="eq-info">
                  <div class="eq-value">{{ equipmentStats.running }}</div>
                  <div class="eq-label">运行中</div>
                </div>
              </div>
              <div class="equipment-item idle">
                <div class="eq-icon">
                  <el-icon><Clock /></el-icon>
                </div>
                <div class="eq-info">
                  <div class="eq-value">{{ equipmentStats.idle }}</div>
                  <div class="eq-label">空闲</div>
                </div>
              </div>
              <div class="equipment-item maintenance">
                <div class="eq-icon">
                  <el-icon><Tools /></el-icon>
                </div>
                <div class="eq-info">
                  <div class="eq-value">{{ equipmentStats.maintenance }}</div>
                  <div class="eq-label">维护中</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </aside>

      <!-- 中间主体区域 -->
      <main class="main-panel">
        <!-- 工单进度展示 -->
        <div class="panel-card full-height">
          <div class="card-header">
            <span class="card-title">工单进度监控</span>
            <div class="time-range">
              <el-radio-group v-model="timeRange" size="small">
                <el-radio-button label="today">今日</el-radio-button>
                <el-radio-button label="week">本周</el-radio-button>
                <el-radio-button label="month">本月</el-radio-button>
              </el-radio-group>
            </div>
          </div>
          <div class="card-body scrollable">
            <div class="workorder-list">
              <div class="workorder-item" v-for="wo in workOrderList" :key="wo.id">
                <div class="wo-header">
                  <div class="wo-info">
                    <span class="wo-code">{{ wo.wo_code }}</span>
                    <el-tag :type="getStatusType(wo.status)" size="small">
                      {{ getStatusName(wo.status) }}
                    </el-tag>
                  </div>
                  <span class="wo-progress">{{ wo.progress || 0 }}%</span>
                </div>
                <div class="wo-progress-bar">
                  <div class="progress-fill" :style="{ width: (wo.progress || 0) + '%' }"></div>
                </div>
                <div class="wo-footer">
                  <span class="wo-device">{{ wo.device_serial || '未分配' }}</span>
                  <span class="wo-time">{{ wo.plan_end_date || '-' }}</span>
                </div>
              </div>
            </div>
            <el-empty v-if="!workOrderList.length" description="暂无工单数据" />
          </div>
        </div>
      </main>

      <!-- 右侧统计面板 -->
      <aside class="right-panel">
        <!-- 质量统计 -->
        <div class="panel-card">
          <div class="card-header">
            <span class="card-title">质量统计</span>
          </div>
          <div class="card-body">
            <div class="quality-stats">
              <div class="quality-item">
                <div class="quality-ring">
                  <el-progress
                    type="dashboard"
                    :percentage="qualityStats.passRate"
                    :color="qualityColors.pass"
                    :width="100"
                  >
                    <template #default>
                      <span class="quality-value">{{ qualityStats.passRate }}%</span>
                    </template>
                  </el-progress>
                </div>
                <div class="quality-label">合格率</div>
              </div>
              <div class="quality-detail">
                <div class="quality-row">
                  <span class="dot pass"></span>
                  <span>合格</span>
                  <span class="value">{{ qualityStats.pass }}</span>
                </div>
                <div class="quality-row">
                  <span class="dot fail"></span>
                  <span>不合格</span>
                  <span class="value">{{ qualityStats.fail }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 异常告警 -->
        <div class="panel-card">
          <div class="card-header">
            <span class="card-title">异常告警</span>
            <el-badge :value="exceptionStats.pending" :max="99" type="danger" />
          </div>
          <div class="card-body">
            <div class="exception-list">
              <div
                class="exception-item"
                v-for="exc in recentExceptions"
                :key="exc.id"
                :class="'severity-' + exc.severity"
              >
                <div class="exc-header">
                  <el-tag :type="getExcType(exc.exception_type)" size="small">
                    {{ getExcTypeName(exc.exception_type) }}
                  </el-tag>
                  <span class="exc-time">{{ formatTime(exc.create_time) }}</span>
                </div>
                <div class="exc-content">{{ exc.description }}</div>
                <div class="exc-footer">
                  <span class="exc-status" :class="'status-' + exc.status">
                    {{ getExcStatusName(exc.status) }}
                  </span>
                </div>
              </div>
            </div>
            <el-empty v-if="!recentExceptions.length" description="暂无异常" />
          </div>
        </div>

        <!-- 调试统计 -->
        <div class="panel-card">
          <div class="card-header">
            <span class="card-title">调试统计</span>
          </div>
          <div class="card-body">
            <div class="debug-stats">
              <div class="debug-item">
                <div class="debug-value">{{ debugStats.total }}</div>
                <div class="debug-label">调试总数</div>
              </div>
              <div class="debug-item pass">
                <div class="debug-value">{{ debugStats.pass }}</div>
                <div class="debug-label">已合格</div>
              </div>
              <div class="debug-item fail">
                <div class="debug-value">{{ debugStats.fail }}</div>
                <div class="debug-label">不合格</div>
              </div>
              <div class="debug-item pending">
                <div class="debug-value">{{ debugStats.pending }}</div>
                <div class="debug-label">待整改</div>
              </div>
            </div>
          </div>
        </div>
      </aside>
    </div>

    <!-- 底部状态栏 -->
    <footer class="dashboard-footer">
      <div class="footer-item">
        <span class="label">在线设备:</span>
        <span class="value">{{ onlineDevices }}</span>
      </div>
      <div class="footer-item">
        <span class="label">今日工时:</span>
        <span class="value">{{ workingHours }}h</span>
      </div>
      <div class="footer-item">
        <span class="label">产能利用率:</span>
        <span class="value">{{ capacityUtilization }}%</span>
      </div>
      <div class="footer-item">
        <span class="label">系统状态:</span>
        <span class="value status-ok">
          <el-icon><CircleCheck /></el-icon> 正常
        </span>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted, computed } from 'vue'
import { Clock, CircleCheck, Tools } from '@element-plus/icons-vue'
import { dashboardApi } from '@/api/dashboard'

const isDarkMode = ref(false)
const currentTime = ref('')
const currentDate = ref('')
const timeRange = ref('today')

// 统计数据
const stats = reactive({
  todayProduction: 0,
  todayCompleted: 0,
  todayPending: 0,
  todayException: 0
})

// 工单状态统计
const workOrderStats = ref([])

// 工单列表
const workOrderList = ref([])

// 设备状态
const equipmentStats = reactive({
  running: 0,
  idle: 0,
  maintenance: 0
})

// 质量统计
const qualityStats = reactive({
  passRate: 0,
  pass: 0,
  fail: 0
})

const qualityColors = {
  pass: '#67c23a',
  fail: '#f56c6c'
}

// 异常统计
const exceptionStats = reactive({
  total: 0,
  pending: 0,
  processing: 0,
  resolved: 0
})

const recentExceptions = ref([])

// 调试统计
const debugStats = reactive({
  total: 0,
  pass: 0,
  fail: 0,
  pending: 0
})

// 底部统计
const onlineDevices = ref(0)
const workingHours = ref(0)
const capacityUtilization = ref(0)

// 更新时间
let timeInterval = null
let refreshInterval = null

const updateTime = () => {
  const now = new Date()
  currentTime.value = now.toLocaleTimeString('zh-CN', { hour12: false })
  currentDate.value = now.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    weekday: 'long'
  })
}

// 获取工单状态名称
const getStatusName = (status) => {
  const names = {
    1: '待下发',
    2: '生产中',
    3: '采购中',
    4: '待调试',
    5: '待验收',
    6: '已完成'
  }
  return names[status] || '未知'
}

const getStatusType = (status) => {
  const types = {
    1: 'info',
    2: 'primary',
    3: 'warning',
    4: 'success',
    5: 'success',
    6: 'success'
  }
  return types[status] || 'info'
}

// 异常类型
const getExcType = (type) => {
  const types = {
    quality: 'danger',
    equipment: 'warning',
    material: 'info',
    safety: 'danger',
    other: 'info'
  }
  return types[type] || 'info'
}

const getExcTypeName = (type) => {
  const names = {
    quality: '质量',
    equipment: '设备',
    material: '物料',
    safety: '安全',
    other: '其他'
  }
  return names[type] || '其他'
}

const getExcStatusName = (status) => {
  const names = {
    pending: '待处理',
    processing: '处理中',
    resolved: '已解决',
    closed: '已关闭'
  }
  return names[status] || status
}

const formatTime = (datetime) => {
  if (!datetime) return ''
  const d = new Date(datetime)
  const now = new Date()
  const diff = now - d

  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return Math.floor(diff / 60000) + '分钟前'
  if (diff < 86400000) return Math.floor(diff / 3600000) + '小时前'
  return d.toLocaleDateString('zh-CN')
}

// 获取仪表盘数据
const fetchDashboardData = async () => {
  try {
    // 获取工单列表
    const woRes = await dashboardApi.workOrderList({ page_size: 20 })
    workOrderList.value = woRes.list || []

    // 计算工单状态统计
    const statusMap = {}
    workOrderList.value.forEach(wo => {
      statusMap[wo.status] = (statusMap[wo.status] || 0) + 1
    })

    const statusConfig = [
      { status: 1, name: '待下发', color: '#909399' },
      { status: 2, name: '生产中', color: '#409eff' },
      { status: 3, name: '采购中', color: '#e6a23c' },
      { status: 4, name: '待调试', color: '#67c23a' },
      { status: 5, name: '待验收', color: '#67c23a' },
      { status: 6, name: '已完成', color: '#67c23a' }
    ]

    const total = workOrderList.value.length || 1
    workOrderStats.value = statusConfig.map(s => ({
      ...s,
      count: statusMap[s.status] || 0,
      percentage: ((statusMap[s.status] || 0) / total * 100).toFixed(1)
    }))

    // 更新今日统计
    stats.todayProduction = workOrderList.value.filter(w => w.status >= 2 && w.status <= 5).length
    stats.todayCompleted = workOrderList.value.filter(w => w.status === 6).length
    stats.todayPending = workOrderList.value.filter(w => w.status === 1).length

    // 获取异常统计
    try {
      const excRes = await dashboardApi.exceptionStats()
      exceptionStats.total = excRes.total || 0
      exceptionStats.pending = excRes.pending || 0
      exceptionStats.processing = excRes.processing || 0
      exceptionStats.resolved = excRes.resolved || 0
      stats.todayException = exceptionStats.pending
      recentExceptions.value = excRes.recent || []
    } catch (e) {
      console.error('Fetch exception stats failed:', e)
    }

    // 模拟设备统计
    equipmentStats.running = Math.floor(Math.random() * 5) + 8
    equipmentStats.idle = Math.floor(Math.random() * 3) + 1
    equipmentStats.maintenance = Math.floor(Math.random() * 2)

    // 模拟质量统计
    qualityStats.pass = Math.floor(Math.random() * 50) + 90
    qualityStats.fail = Math.floor(Math.random() * 10)
    qualityStats.passRate = Math.round(qualityStats.pass / (qualityStats.pass + qualityStats.fail) * 100)

    // 模拟调试统计
    debugStats.total = Math.floor(Math.random() * 20) + 30
    debugStats.pass = Math.floor(Math.random() * 15) + 20
    debugStats.fail = Math.floor(Math.random() * 5)
    debugStats.pending = Math.floor(Math.random() * 5) + 2

    // 更新底部统计
    onlineDevices.value = equipmentStats.running + equipmentStats.idle
    workingHours.value = (Math.random() * 2 + 7).toFixed(1)
    capacityUtilization.value = Math.floor(Math.random() * 20) + 75

  } catch (error) {
    console.error('Fetch dashboard data failed:', error)
  }
}

onMounted(() => {
  updateTime()
  fetchDashboardData()

  timeInterval = setInterval(updateTime, 1000)
  refreshInterval = setInterval(fetchDashboardData, 30000) // 每30秒刷新
})

onUnmounted(() => {
  if (timeInterval) clearInterval(timeInterval)
  if (refreshInterval) clearInterval(refreshInterval)
})
</script>

<style scoped>
.dashboard-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
  color: #fff;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.dashboard-container.dark-mode {
  background: linear-gradient(135deg, #0f0f1a 0%, #1a1a2e 100%);
}

/* 头部 */
.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 40px;
  background: rgba(0, 0, 0, 0.3);
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.header-left .time,
.header-right .date {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.7);
}

.dashboard-header .title {
  font-size: 28px;
  font-weight: 600;
  color: #fff;
  text-shadow: 0 0 20px rgba(64, 158, 255, 0.5);
  margin: 0;
}

/* 主体 */
.dashboard-body {
  flex: 1;
  display: flex;
  gap: 20px;
  padding: 20px;
  overflow: hidden;
}

.left-panel,
.right-panel {
  width: 320px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.main-panel {
  flex: 1;
  min-width: 0;
}

/* 面板卡片 */
.panel-card {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.1);
  overflow: hidden;
}

.panel-card.full-height {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: #fff;
}

.card-body {
  padding: 15px 20px;
}

.card-body.scrollable {
  flex: 1;
  overflow-y: auto;
  max-height: calc(100vh - 280px);
}

/* 统计卡片 */
.stat-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 15px;
}

.stat-item {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 8px;
  padding: 15px;
  text-align: center;
}

.stat-item.primary .stat-value { color: #409eff; }
.stat-item.success .stat-value { color: #67c23a; }
.stat-item.warning .stat-value { color: #e6a23c; }
.stat-item.danger .stat-value { color: #f56c6c; }

.stat-value {
  font-size: 32px;
  font-weight: 700;
}

.stat-label {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.6);
  margin-top: 5px;
}

/* 工单状态 */
.status-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.status-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.status-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.status-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
}

.status-name {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.8);
}

.status-value {
  font-size: 18px;
  font-weight: 600;
  color: #fff;
}

.progress-bar {
  display: flex;
  height: 8px;
  border-radius: 4px;
  overflow: hidden;
  margin-top: 15px;
  background: rgba(255, 255, 255, 0.1);
}

.progress-segment {
  height: 100%;
  transition: width 0.3s ease;
}

/* 设备状态 */
.equipment-stats {
  display: flex;
  justify-content: space-around;
}

.equipment-item {
  display: flex;
  align-items: center;
  gap: 10px;
}

.eq-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
}

.equipment-item.running .eq-icon {
  background: rgba(103, 194, 58, 0.2);
  color: #67c23a;
}

.equipment-item.idle .eq-icon {
  background: rgba(230, 162, 60, 0.2);
  color: #e6a23c;
}

.equipment-item.maintenance .eq-icon {
  background: rgba(64, 158, 255, 0.2);
  color: #409eff;
}

.eq-value {
  font-size: 24px;
  font-weight: 700;
  color: #fff;
}

.eq-label {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.6);
}

/* 工单列表 */
.workorder-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.workorder-item {
  background: rgba(255, 255, 255, 0.03);
  border-radius: 8px;
  padding: 15px;
  border: 1px solid rgba(255, 255, 255, 0.05);
}

.wo-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.wo-info {
  display: flex;
  align-items: center;
  gap: 10px;
}

.wo-code {
  font-size: 14px;
  font-weight: 600;
  color: #fff;
}

.wo-progress {
  font-size: 14px;
  font-weight: 600;
  color: #409eff;
}

.wo-progress-bar {
  height: 6px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 3px;
  overflow: hidden;
  margin-bottom: 10px;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #409eff, #67c23a);
  border-radius: 3px;
  transition: width 0.3s ease;
}

.wo-footer {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.5);
}

/* 质量统计 */
.quality-stats {
  display: flex;
  align-items: center;
  justify-content: space-around;
}

.quality-value {
  font-size: 24px;
  font-weight: 700;
  color: #fff;
}

.quality-detail {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.quality-row {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
}

.quality-row .dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.quality-row .dot.pass { background: #67c23a; }
.quality-row .dot.fail { background: #f56c6c; }

.quality-row .value {
  margin-left: auto;
  font-weight: 600;
  color: #fff;
}

/* 异常列表 */
.exception-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.exception-item {
  background: rgba(255, 255, 255, 0.03);
  border-radius: 6px;
  padding: 10px;
  border-left: 3px solid #e6a23c;
}

.exception-item.severity-high,
.exception-item.severity-critical {
  border-left-color: #f56c6c;
}

.exc-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 5px;
}

.exc-time {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.5);
}

.exc-content {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.8);
  margin-bottom: 5px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.exc-footer {
  display: flex;
  justify-content: flex-end;
}

.exc-status {
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 4px;
}

.exc-status.status-pending { background: rgba(230, 162, 60, 0.2); color: #e6a23c; }
.exc-status.status-processing { background: rgba(64, 158, 255, 0.2); color: #409eff; }
.exc-status.status-resolved { background: rgba(103, 194, 58, 0.2); color: #67c23a; }

/* 调试统计 */
.debug-stats {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 15px;
}

.debug-item {
  text-align: center;
  padding: 15px;
  background: rgba(255, 255, 255, 0.03);
  border-radius: 8px;
}

.debug-item.pass { border-top: 2px solid #67c23a; }
.debug-item.fail { border-top: 2px solid #f56c6c; }
.debug-item.pending { border-top: 2px solid #e6a23c; }

.debug-value {
  font-size: 28px;
  font-weight: 700;
  color: #fff;
}

.debug-label {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.6);
  margin-top: 5px;
}

/* 底部状态栏 */
.dashboard-footer {
  display: flex;
  justify-content: center;
  gap: 60px;
  padding: 15px 40px;
  background: rgba(0, 0, 0, 0.3);
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.footer-item {
  display: flex;
  align-items: center;
  gap: 10px;
}

.footer-item .label {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.6);
}

.footer-item .value {
  font-size: 14px;
  font-weight: 600;
  color: #fff;
}

.footer-item .value.status-ok {
  display: flex;
  align-items: center;
  gap: 5px;
  color: #67c23a;
}

/* 滚动条 */
::-webkit-scrollbar {
  width: 6px;
}

::-webkit-scrollbar-track {
  background: rgba(255, 255, 255, 0.05);
}

::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.2);
  border-radius: 3px;
}
</style>
