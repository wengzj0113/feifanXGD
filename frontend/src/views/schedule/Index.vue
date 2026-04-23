<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">排程看板</h2>
      <div class="header-actions">
        <el-radio-group v-model="timeRange" size="default" @change="handleTimeRangeChange">
          <el-radio-button label="week">本周</el-radio-button>
          <el-radio-button label="month">本月</el-radio-button>
          <el-radio-button label="quarter">本季度</el-radio-button>
        </el-radio-group>
        <el-button type="primary" @click="handleAutoSchedule">
          <el-icon><MagicStick /></el-icon>
          自动排程
        </el-button>
        <el-button @click="fetchData">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>
    </div>

    <!-- 产能概览 -->
    <el-row :gutter="20" style="margin-bottom: 20px">
      <el-col :span="8">
        <el-card shadow="hover">
          <el-statistic title="排程工单数" :value="workOrders.length">
            <template #prefix><el-icon color="#409eff"><List /></el-icon></template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <el-statistic title="平均产能利用率" :value="avgUtilization + '%'">
            <template #prefix><el-icon color="#e6a23c"><DataLine /></el-icon></template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover">
          <el-statistic title="冲突工单数" :value="conflictCount">
            <template #prefix><el-icon color="#f56c6c"><Warning /></el-icon></template>
          </el-statistic>
        </el-card>
      </el-col>
    </el-row>

    <!-- 甘特图视图 -->
    <el-card>
      <template #header>
        <span>工单甘特图</span>
      </template>

      <!-- 时间轴头部 -->
      <div class="gantt-container">
        <div class="gantt-header">
          <div class="gantt-row-header">工单编号</div>
          <div class="gantt-timeline">
            <div
              v-for="date in timelineDates"
              :key="date"
              class="gantt-day"
              :class="{ 'is-today': date === todayStr }"
            >
              {{ formatDayHeader(date) }}
            </div>
          </div>
        </div>

        <!-- 工单行 -->
        <div class="gantt-body">
          <div
            v-for="wo in workOrders"
            :key="wo.id"
            class="gantt-row"
          >
            <div class="gantt-row-header">
              <div class="wo-info">
                <el-link type="primary" @click="handleViewWo(wo)">{{ wo.wo_code }}</el-link>
                <el-tag :type="getStatusType(wo.status)" size="small">{{ wo.status_name }}</el-tag>
              </div>
              <div class="wo-progress-text">{{ wo.progress }}%</div>
            </div>
            <div class="gantt-timeline">
              <div v-for="date in timelineDates" :key="date" class="gantt-day-cell">
                <div
                  v-if="isInRange(wo, date)"
                  class="gantt-bar"
                  :style="getBarStyle(wo, date)"
                  @click="handleEditSchedule(wo)"
                >
                  <span class="bar-label">{{ wo.product_model }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <el-empty v-if="!workOrders.length" description="暂无排程数据" />
    </el-card>

    <!-- 手动调整对话框 -->
    <el-dialog v-model="editVisible" title="调整排程" width="500px">
      <el-form ref="editFormRef" :model="editForm" label-width="100px">
        <el-form-item label="工单编号">
          <span>{{ editForm.wo_code }}</span>
        </el-form-item>
        <el-form-item label="设备序列号">
          {{ editForm.device_serial || '-' }}
        </el-form-item>
        <el-form-item label="计划开始">
          <el-date-picker
            v-model="editForm.plan_start_date"
            type="date"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="计划结束">
          <el-date-picker
            v-model="editForm.plan_end_date"
            type="date"
            value-format="YYYY-MM-DD"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="优先级">
          <el-input-number v-model="editForm.priority" :min="1" :max="10" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSaveSchedule">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { MagicStick, Refresh, List, DataLine, Warning } from '@element-plus/icons-vue'
import { scheduleApi } from '@/api/schedule'

const timeRange = ref('week')
const loading = ref(false)
const workOrders = ref([])
const capacityData = ref([])
const submitting = ref(false)
const editVisible = ref(false)
const editFormRef = ref(null)
const editForm = reactive({
  wo_id: null,
  wo_code: '',
  device_serial: '',
  plan_start_date: '',
  plan_end_date: '',
  priority: 5
})

const today = new Date()
const todayStr = today.toISOString().split('T')[0]

// 生成时间轴日期
const timelineDates = computed(() => {
  const dates = []
  const start = new Date(today)
  start.setDate(start.getDate() - 7)

  const end = new Date(today)
  end.setDate(end.getDate() + 30)

  const current = new Date(start)
  while (current <= end) {
    dates.push(current.toISOString().split('T')[0])
    current.setDate(current.getDate() + 1)
  }
  return dates
})

const avgUtilization = computed(() => {
  if (!capacityData.value.length) return 0
  const sum = capacityData.value.reduce((acc, d) => acc + d.capacity_used, 0)
  return Math.round(sum / capacityData.value.length)
})

const conflictCount = computed(() => 0) // 简化：实际应从API获取

const formatDayHeader = (dateStr) => {
  const d = new Date(dateStr)
  return `${d.getMonth() + 1}/${d.getDate()}`
}

const getStatusType = (status) => {
  return { 1: 'info', 2: 'primary', 3: 'warning', 4: 'success', 5: 'success', 6: 'success' }[status] || 'info'
}

const isInRange = (wo, date) => {
  if (!wo.plan_start_date || !wo.plan_end_date) return false
  return date >= wo.plan_start_date && date <= wo.plan_end_date
}

const getBarStyle = (wo, date) => {
  const start = new Date(wo.plan_start_date)
  const end = new Date(wo.plan_end_date)
  const current = new Date(date)

  // 计算位置
  const totalDays = (end - start) / (1000 * 60 * 60 * 24) + 1
  const dayIndex = (current - start) / (1000 * 60 * 60 * 24)

  const width = Math.min(100, (100 / totalDays) * (totalDays - dayIndex))
  const opacity = 1 - (dayIndex / totalDays) * 0.3

  return {
    width: `${width}%`,
    opacity
  }
}

const fetchData = async () => {
  loading.value = true
  try {
    const startDate = new Date(today)
    startDate.setDate(startDate.getDate() - 7)
    const endDate = new Date(today)
    endDate.setDate(endDate.getDate() + 30)

    const [woRes, capRes] = await Promise.all([
      scheduleApi.list({
        start_date: startDate.toISOString().split('T')[0],
        end_date: endDate.toISOString().split('T')[0],
        page_size: 50
      }),
      scheduleApi.capacityOverview({
        start_date: startDate.toISOString().split('T')[0],
        end_date: endDate.toISOString().split('T')[0]
      })
    ])

    workOrders.value = woRes.list || []
    capacityData.value = capRes.list || []
  } catch (error) {
    console.error('Fetch failed:', error)
  } finally {
    loading.value = false
  }
}

const handleTimeRangeChange = () => {
  fetchData()
}

const handleViewWo = (wo) => {
  // 跳转到工单详情
  window.location.href = `/work-order/${wo.id}`
}

const handleEditSchedule = (wo) => {
  editForm.wo_id = wo.id
  editForm.wo_code = wo.wo_code
  editForm.device_serial = wo.device_serial
  editForm.plan_start_date = wo.plan_start_date
  editForm.plan_end_date = wo.plan_end_date
  editForm.priority = wo.priority || 5
  editVisible.value = true
}

const handleSaveSchedule = async () => {
  submitting.value = true
  try {
    await scheduleApi.manualAdjust({
      wo_id: editForm.wo_id,
      plan_start_date: editForm.plan_start_date,
      plan_end_date: editForm.plan_end_date,
      priority: editForm.priority
    })
    ElMessage.success('排程已调整')
    editVisible.value = false
    fetchData()
  } catch (error) {
    ElMessage.error(error.message || '保存失败')
  } finally {
    submitting.value = false
  }
}

const handleAutoSchedule = async () => {
  if (!workOrders.value.length) {
    ElMessage.warning('没有需要排程的工单')
    return
  }

  try {
    const res = await scheduleApi.autoSchedule({
      wo_ids: workOrders.value.map(wo => wo.id)
    })
    ElMessage.success(`排程完成，已处理 ${res.scheduled} 个工单`)
    fetchData()
  } catch (error) {
    ElMessage.error(error.message || '排程失败')
  }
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
  font-size: 20px;
  font-weight: 600;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.gantt-container {
  overflow-x: auto;
}

.gantt-header {
  display: flex;
  border-bottom: 1px solid #e6e6e6;
  background: #f5f7fa;
  position: sticky;
  top: 0;
}

.gantt-row {
  display: flex;
  border-bottom: 1px solid #f0f0f0;
  min-height: 50px;
}

.gantt-row-header {
  width: 160px;
  min-width: 160px;
  padding: 10px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  border-right: 1px solid #e6e6e6;
  flex-shrink: 0;
}

.wo-info {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 4px;
}

.wo-progress-text {
  font-size: 12px;
  color: #409eff;
}

.gantt-timeline {
  display: flex;
  flex: 1;
}

.gantt-day,
.gantt-day-cell {
  width: 40px;
  min-width: 40px;
  text-align: center;
  border-right: 1px solid #f0f0f0;
}

.gantt-day {
  padding: 8px 0;
  font-size: 12px;
  color: #909399;
}

.gantt-day.is-today {
  background: #e6f7ff;
  color: #409eff;
  font-weight: 600;
}

.gantt-day-cell {
  position: relative;
  min-height: 50px;
}

.gantt-bar {
  position: absolute;
  top: 8px;
  left: 2px;
  height: 34px;
  background: linear-gradient(90deg, #409eff, #67c23a);
  border-radius: 4px;
  color: #fff;
  font-size: 11px;
  display: flex;
  align-items: center;
  padding: 0 6px;
  cursor: pointer;
  overflow: hidden;
  white-space: nowrap;
  transition: all 0.2s;
}

.gantt-bar:hover {
  filter: brightness(1.1);
  transform: scaleY(1.1);
}

.bar-label {
  overflow: hidden;
  text-overflow: ellipsis;
}
</style>
