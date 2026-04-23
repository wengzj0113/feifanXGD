<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">工单Gantt图</h2>
      <div class="header-actions">
        <el-select v-model="timeRange" size="default" style="width: 150px; margin-right: 10px">
          <el-option label="近1周" :value="7" />
          <el-option label="近2周" :value="14" />
          <el-option label="近1月" :value="30" />
          <el-option label="近3月" :value="90" />
        </el-select>
        <el-button type="primary" @click="fetchData">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>
    </div>

    <!-- Gantt图表 -->
    <el-card v-loading="loading">
      <div class="gantt-container" ref="ganttContainer">
        <!-- 左侧：工单列表 -->
        <div class="gantt-sidebar">
          <div class="gantt-sidebar-header">
            <span>工单编号</span>
          </div>
          <div
            v-for="item in ganttData"
            :key="item.id"
            class="gantt-sidebar-row"
            :style="{ height: rowHeight + 'px' }"
          >
            <el-link type="primary" @click="handleViewWorkOrder(item)">
              {{ item.wo_code }}
            </el-link>
            <el-tag :type="getStatusType(item.status)" size="small">
              {{ item.status_name }}
            </el-tag>
          </div>
        </div>

        <!-- 右侧：时间轴 -->
        <div class="gantt-timeline" ref="timelineContainer" @scroll="handleTimelineScroll">
          <!-- 时间轴头部 -->
          <div class="gantt-timeline-header" :style="{ width: timelineWidth + 'px' }">
            <div
              v-for="(day, index) in timelineDays"
              :key="index"
              class="gantt-day-cell"
              :class="{ 'is-today': isToday(day), 'is-weekend': isWeekend(day) }"
              :style="{ width: dayWidth + 'px' }"
            >
              <div class="day-date">{{ formatDay(day) }}</div>
              <div class="day-week">{{ formatWeek(day) }}</div>
            </div>
          </div>

          <!-- 时间轴内容 -->
          <div class="gantt-timeline-body" :style="{ width: timelineWidth + 'px' }">
            <div
              v-for="item in ganttData"
              :key="'row-' + item.id"
              class="gantt-timeline-row"
              :style="{ height: rowHeight + 'px' }"
            >
              <!-- 背景格子 -->
              <div
                v-for="(day, index) in timelineDays"
                :key="'bg-' + index"
                class="gantt-timeline-cell"
                :class="{ 'is-today': isToday(day), 'is-weekend': isWeekend(day) }"
                :style="{ width: dayWidth + 'px' }"
              />
              <!-- 进度条 -->
              <div
                v-if="item.start_date && item.end_date"
                class="gantt-bar"
                :class="getBarClass(item)"
                :style="getBarStyle(item)"
                :title="getBarTitle(item)"
              >
                <div class="gantt-bar-progress" :style="{ width: item.progress + '%' }" />
                <span class="gantt-bar-text">{{ item.progress }}%</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </el-card>

    <!-- 统计信息 -->
    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="工单总数" :value="stats.total" />
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="进行中" :value="stats.inProgress">
            <template #prefix>
              <el-icon color="#409eff"><Loading /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="已完成" :value="stats.completed">
            <template #prefix>
              <el-icon color="#67c23a"><CircleCheck /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <el-statistic title="已交付" :value="stats.delivered">
            <template #prefix>
              <el-icon color="#909399"><Van /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Refresh, Loading, CircleCheck, Van } from '@element-plus/icons-vue'
import workOrderApi from '@/api/workOrder'
import { formatDate } from '@/utils'

const router = useRouter()

const loading = ref(false)
const ganttData = ref([])
const timeRange = ref(30)
const rowHeight = 50
const dayWidth = 40

const ganttContainer = ref(null)
const timelineContainer = ref(null)

// 生成时间轴天数
const timelineDays = computed(() => {
  const days = []
  const today = new Date()
  const start = new Date(today)
  start.setDate(start.getDate() - 7)

  for (let i = 0; i < timeRange.value + 14; i++) {
    const day = new Date(start)
    day.setDate(day.getDate() + i)
    days.push(day)
  }
  return days
})

// 时间轴总宽度
const timelineWidth = computed(() => {
  return timelineDays.value.length * dayWidth
})

// 统计信息
const stats = computed(() => {
  const total = ganttData.value.length
  const inProgress = ganttData.value.filter(w => [2, 3, 4, 5].includes(w.status)).length
  const completed = ganttData.value.filter(w => w.status === 6 || w.status === 7).length
  const delivered = ganttData.value.filter(w => w.status === 8).length
  return { total, inProgress, completed, delivered }
})

// 格式化日期
const formatDay = (date) => {
  return date.getDate()
}

const formatWeek = (date) => {
  const weeks = ['日', '一', '二', '三', '四', '五', '六']
  return '周' + weeks[date.getDay()]
}

const isToday = (date) => {
  const today = new Date()
  return date.toDateString() === today.toDateString()
}

const isWeekend = (date) => {
  const day = date.getDay()
  return day === 0 || day === 6
}

// 获取状态标签类型
const getStatusType = (status) => {
  const types = {
    0: 'info',     // 待设计
    1: '',         // 设计完成
    2: 'warning',  // 已下发
    3: 'warning',  // 采购中
    4: 'primary',  // 组装中
    5: 'primary',  // 调试中
    6: 'success',  // 调试合格
    7: 'success',  // 出厂
    8: 'success'   // 已交付
  }
  return types[status] || 'info'
}

const getStatusName = (status) => {
  const names = {
    0: '待设计',
    1: '设计完成',
    2: '已下发',
    3: '采购中',
    4: '组装中',
    5: '调试中',
    6: '调试合格',
    7: '出厂',
    8: '已交付'
  }
  return names[status] || '未知'
}

// 计算进度条样式
const getBarStyle = (item) => {
  if (!item.start_date) return {}

  const startDate = new Date(item.start_date)
  const endDate = item.end_date ? new Date(item.end_date) : new Date(startDate)
  endDate.setDate(endDate.getDate() + 30) // 默认30天周期

  const timelineStart = timelineDays.value[0]

  const startOffset = Math.max(0, Math.floor((startDate - timelineStart) / (1000 * 60 * 60 * 24)))
  const endOffset = Math.floor((endDate - timelineStart) / (1000 * 60 * 60 * 24)) + 1

  const left = startOffset * dayWidth
  const width = Math.max(dayWidth, (endOffset - startOffset) * dayWidth)

  return {
    left: left + 'px',
    width: width + 'px'
  }
}

const getBarClass = (item) => {
  return {
    'is-completed': item.status === 8,
    'is-warning': [4, 5].includes(item.status),
    'is-primary': [2, 3].includes(item.status)
  }
}

const getBarTitle = (item) => {
  return `${item.wo_code}\n状态: ${getStatusName(item.status)}\n进度: ${item.progress}%\n开始: ${item.start_date || '-'}`
}

// 滚动同步
const handleTimelineScroll = () => {
  // 可以实现左右滚动同步
}

// 查看工单详情
const handleViewWorkOrder = (item) => {
  router.push(`/work-order/${item.id}`)
}

// 获取工单列表
const fetchData = async () => {
  loading.value = true
  try {
    const res = await workOrderApi.list({
      page: 1,
      page_size: 100
    })

    // 转换为Gantt数据格式
    ganttData.value = (res.list || []).map(wo => ({
      id: wo.id,
      wo_code: wo.wo_code,
      device_type: wo.device_type,
      status: wo.status,
      status_name: wo.status_name,
      start_date: wo.issue_time || wo.create_time,
      end_date: wo.delivery_date,
      progress: getProgressByStatus(wo.status)
    }))
  } catch (error) {
    console.error('Fetch data failed:', error)
  } finally {
    loading.value = false
  }
}

const getProgressByStatus = (status) => {
  const progressMap = {
    0: 0,
    1: 15,
    2: 25,
    3: 40,
    4: 55,
    5: 70,
    6: 85,
    7: 95,
    8: 100
  }
  return progressMap[status] || 0
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-title {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
}

.header-actions {
  display: flex;
  align-items: center;
}

.gantt-container {
  display: flex;
  border: 1px solid #ebeef5;
  border-radius: 4px;
  overflow: hidden;
  max-height: 600px;
  overflow-y: auto;
}

.gantt-sidebar {
  width: 300px;
  flex-shrink: 0;
  border-right: 1px solid #ebeef5;
  background: #fafafa;
}

.gantt-sidebar-header {
  height: 50px;
  display: flex;
  align-items: center;
  padding: 0 15px;
  font-weight: 600;
  background: #f5f7fa;
  border-bottom: 1px solid #ebeef5;
}

.gantt-sidebar-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 15px;
  border-bottom: 1px solid #f0f0f0;
}

.gantt-timeline {
  flex: 1;
  overflow-x: auto;
  overflow-y: hidden;
}

.gantt-timeline-header {
  display: flex;
  height: 50px;
  background: #f5f7fa;
  border-bottom: 1px solid #ebeef5;
}

.gantt-day-cell {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border-right: 1px solid #f0f0f0;
  font-size: 12px;
}

.gantt-day-cell.is-today {
  background: #ecf5ff;
}

.gantt-day-cell.is-weekend {
  background: #fafafa;
}

.day-date {
  font-weight: 600;
}

.day-week {
  font-size: 10px;
  color: #909399;
}

.gantt-timeline-body {
  position: relative;
}

.gantt-timeline-row {
  position: relative;
  border-bottom: 1px solid #f0f0f0;
}

.gantt-timeline-cell {
  position: absolute;
  top: 0;
  height: 100%;
  border-right: 1px solid #f0f0f0;
}

.gantt-timeline-cell.is-today {
  background: rgba(64, 158, 255, 0.05);
}

.gantt-timeline-cell.is-weekend {
  background: #fafafa;
}

.gantt-bar {
  position: absolute;
  top: 8px;
  height: 34px;
  background: #409eff;
  border-radius: 4px;
  display: flex;
  align-items: center;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.3s;
  z-index: 1;
}

.gantt-bar:hover {
  transform: scaleY(1.1);
  box-shadow: 0 2px 8px rgba(64, 158, 255, 0.4);
}

.gantt-bar.is-completed {
  background: #67c23a;
}

.gantt-bar.is-warning {
  background: #e6a23c;
}

.gantt-bar.is-primary {
  background: #409eff;
}

.gantt-bar-progress {
  position: absolute;
  left: 0;
  top: 0;
  height: 100%;
  background: rgba(255, 255, 255, 0.3);
  transition: width 0.3s;
}

.gantt-bar-text {
  position: relative;
  padding-left: 8px;
  font-size: 12px;
  color: #fff;
  font-weight: 500;
  white-space: nowrap;
}
</style>
