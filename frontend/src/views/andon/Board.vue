<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">安灯看板</h2>
      <div class="header-actions">
        <el-select v-model="selectedLine" placeholder="选择产线" clearable @change="fetchBoard" style="width: 160px">
          <el-option label="全部产线" :value="null" />
          <el-option v-for="line in lineOptions" :key="line.id" :label="line.name" :value="line.id" />
        </el-select>
        <el-button @click="fetchBoard">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
        <el-button type="primary" @click="autoRefresh = !autoRefresh">
          <el-icon><Timer /></el-icon>
          {{ autoRefresh ? '停止刷新' : '自动刷新' }}
        </el-button>
      </div>
    </div>

    <!-- 汇总统计 -->
    <el-row :gutter="16" style="margin-bottom: 20px">
      <el-col :span="6">
        <div class="stat-card stat-normal" @click="selectedLine = null; fetchBoard()">
          <div class="stat-value">{{ summary.normal_count }}</div>
          <div class="stat-label">正常</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card stat-active">
          <div class="stat-value">{{ summary.active_count }}</div>
          <div class="stat-label">进行中</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card stat-critical">
          <div class="stat-value">{{ summary.critical_count }}</div>
          <div class="stat-label">紧急</div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card stat-high">
          <div class="stat-value">{{ summary.high_count }}</div>
          <div class="stat-label">高优先级</div>
        </div>
      </el-col>
    </el-row>

    <!-- 工位看板卡片 -->
    <div class="board-grid">
      <div
        v-for="station in boardData"
        :key="station.station_id"
        class="station-card"
        :style="{ '--status-color': station.overall_color }"
        :class="{ 'has-event': station.active_count > 0 }"
        @click="openStationDetail(station)"
      >
        <!-- 状态指示灯 -->
        <div class="station-indicator">
          <span class="indicator-dot" :style="{ background: station.overall_color }"></span>
          <span class="indicator-label">{{ statusLabel(station.overall_status) }}</span>
        </div>

        <!-- 工位信息 -->
        <div class="station-info">
          <div class="station-name">{{ station.station_name }}</div>
          <div class="station-code">{{ station.station_code }}</div>
          <div class="station-line">{{ station.line_name }} · {{ station.area }}</div>
        </div>

        <!-- 事件数量徽章 -->
        <div class="event-badge" v-if="station.active_count > 0">
          <el-badge :value="station.active_count" :type="station.critical_count > 0 ? 'danger' : 'warning'" />
        </div>

        <!-- 活跃事件列表 -->
        <div class="event-list" v-if="station.events && station.events.length > 0">
          <div
            v-for="ev in station.events.slice(0, 3)"
            :key="ev.id"
            class="event-item"
            :style="{ '--event-color': ev.color }"
          >
            <div class="event-header">
              <span class="event-type">{{ ev.event_type_name }}</span>
              <span class="event-severity" :class="`sev-${ev.severity}`">{{ ev.severity_name }}</span>
            </div>
            <div class="event-time">
              <el-icon size="12"><Clock /></el-icon>
              {{ formatElapsed(ev.elapsed_seconds) }}
            </div>
          </div>
        </div>

        <!-- 触发按钮 -->
        <div class="station-actions" @click.stop>
          <el-button
            v-for="et in eventTypeOptions"
            :key="et.value"
            size="small"
            :style="{ '--btn-color': et.color }"
            class="trigger-btn"
            @click="triggerEvent(station.station_id, et.value)"
          >
            {{ et.label }}
          </el-button>
        </div>
      </div>
    </div>

    <!-- 空状态 -->
    <el-empty v-if="boardData.length === 0 && !loading" description="暂无工位数据" />

    <!-- 工位详情抽屉 -->
    <el-drawer v-model="drawerVisible" :title="currentStation?.station_name" size="480px">
      <template v-if="currentStation">
        <div class="drawer-stats">
          <el-row :gutter="12">
            <el-col :span="8">
              <div class="drawer-stat">
                <div class="drawer-stat-value">{{ currentStation.active_count }}</div>
                <div class="drawer-stat-label">进行中</div>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="drawer-stat">
                <div class="drawer-stat-value text-danger">{{ currentStation.critical_count }}</div>
                <div class="drawer-stat-label">紧急</div>
              </div>
            </el-col>
            <el-col :span="8">
              <div class="drawer-stat">
                <div class="drawer-stat-value text-warning">{{ currentStation.high_count }}</div>
                <div class="drawer-stat-label">高优先级</div>
              </div>
            </el-col>
          </el-row>
        </div>

        <el-divider>活跃事件</el-divider>

        <div class="event-detail-list">
          <div
            v-for="ev in currentStation.events"
            :key="ev.id"
            class="event-detail-item"
            :style="{ '--event-color': ev.color }"
          >
            <div class="detail-header">
              <el-tag :color="ev.color" size="small">{{ ev.event_type_name }}</el-tag>
              <el-tag :type="severityTagType(ev.severity)" size="small">{{ ev.severity_name }}</el-tag>
            </div>
            <div class="detail-body">
              <div v-if="ev.wo_code">工单: {{ ev.wo_code }}</div>
              <div v-if="ev.device_serial">设备: {{ ev.device_serial }}</div>
              <div v-if="ev.description">{{ ev.description }}</div>
            </div>
            <div class="detail-footer">
              <span>触发: {{ ev.trigger_time }}</span>
              <span>已过: {{ formatElapsed(ev.elapsed_seconds) }}</span>
            </div>
            <div class="detail-actions">
              <el-button
                v-if="ev.status === 'active'"
                type="warning"
                size="small"
                @click="acknowledgeEvent(ev.id)"
              >
                确认
              </el-button>
              <el-button
                v-if="ev.status === 'acknowledged' || ev.status === 'active'"
                type="success"
                size="small"
                @click="openResolveDialog(ev)"
              >
                解决
              </el-button>
            </div>
          </div>
          <el-empty v-if="!currentStation.events || currentStation.events.length === 0" description="无活跃事件" />
        </div>
      </template>
    </el-drawer>

    <!-- 解决事件对话框 -->
    <el-dialog v-model="resolveDialogVisible" title="解决事件" width="400px">
      <el-form label-width="80px">
        <el-form-item label="处理措施">
          <el-input v-model="resolveForm.resolution" type="textarea" :rows="3" placeholder="请输入处理措施" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="resolveDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmResolve">确认解决</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Refresh, Timer, Clock } from '@element-plus/icons-vue'
import { andonApi } from '@/api/andon'

// 事件类型选项（锂电池设备行业专用）
const eventTypeOptions = [
  { value: 'formation_alarm', label: '化成报警', color: '#F5222D' },
  { value: 'temp_deviation', label: '温度偏差', color: '#FA8C16' },
  { value: 'pressure_alarm', label: '压力异常', color: '#FF4D4F' },
  { value: 'gas_leak', label: '气密泄漏', color: '#EB2F96' },
  { value: 'comm_fault', label: '通讯故障', color: '#722ED1' },
  { value: 'material_shortage', label: '物料短缺', color: '#FAAD14' },
  { value: 'quality_alarm', label: '品质异常', color: '#FA8C16' },
  { value: 'safety_alarm', label: '安全告警', color: '#F5222D' },
  { value: 'resume', label: '恢复', color: '#52C41A' },
]

const statusLabel = (status) => ({
  formation_alarm: '化成报警', temp_deviation: '温度偏差',
  pressure_alarm: '压力异常', gas_leak: '气密泄漏',
  comm_fault: '通讯故障', material_shortage: '物料短缺',
  quality_alarm: '品质异常', safety_alarm: '安全告警',
  resume: '恢复', other: '其他'
}[status] || '正常')

const severityTagType = (sev) => ({
  low: 'info', medium: 'warning', high: 'danger', critical: 'danger'
}[sev] || 'info')

const formatElapsed = (seconds) => {
  if (!seconds) return '0秒'
  const m = Math.floor(seconds / 60)
  const s = seconds % 60
  if (m >= 60) {
    const h = Math.floor(m / 60)
    return `${h}小时${m % 60}分`
  }
  return m > 0 ? `${m}分${s}秒` : `${s}秒`
}

// 状态
const loading = ref(false)
const boardData = ref([])
const summary = ref({ total_stations: 0, normal_count: 0, active_count: 0, critical_count: 0, high_count: 0 })
const selectedLine = ref(null)
const lineOptions = ref([])
const autoRefresh = ref(false)
let refreshTimer = null

// 抽屉
const drawerVisible = ref(false)
const currentStation = ref(null)

// 解决对话框
const resolveDialogVisible = ref(false)
const currentEvent = ref(null)
const resolveForm = reactive({ resolution: '' })

// 拉取看板数据
const fetchBoard = async () => {
  loading.value = true
  try {
    const params = selectedLine.value ? { line_id: selectedLine.value } : {}
    const res = await andonApi.getStationBoard(params)
    if (res.code === 200 || res.success) {
      const data = res.data || res
      boardData.value = data.board_data || []
      summary.value = data.summary || summary.value
    }
  } catch (e) {
    ElMessage.error('获取看板数据失败')
  } finally {
    loading.value = false
  }
}

// 触发事件
const triggerEvent = async (stationId, eventType) => {
  try {
    const res = await andonApi.triggerEvent({ station_id: stationId, event_type: eventType })
    if (res.success !== false && res.code !== 400) {
      ElMessage.success(res.message || '事件已触发')
      fetchBoard()
    } else {
      ElMessage.error(res.message || '触发失败')
    }
  } catch (e) {
    ElMessage.error('触发失败')
  }
}

// 确认事件
const acknowledgeEvent = async (eventId) => {
  try {
    const res = await andonApi.acknowledgeEvent(eventId)
    if (res.success !== false) {
      ElMessage.success('已确认')
      fetchBoard()
      if (drawerVisible.value) openStationDetail(currentStation.value)
    }
  } catch (e) {
    ElMessage.error('确认失败')
  }
}

// 打开解决对话框
const openResolveDialog = (ev) => {
  currentEvent.value = ev
  resolveForm.resolution = ''
  resolveDialogVisible.value = true
}

// 确认解决
const confirmResolve = async () => {
  if (!currentEvent.value) return
  try {
    const res = await andonApi.resolveEvent(currentEvent.value.id, { resolution: resolveForm.resolution })
    if (res.success !== false) {
      ElMessage.success('已解决')
      resolveDialogVisible.value = false
      fetchBoard()
      if (drawerVisible.value) openStationDetail(currentStation.value)
    }
  } catch (e) {
    ElMessage.error('解决失败')
  }
}

// 打开工位详情
const openStationDetail = (station) => {
  currentStation.value = station
  drawerVisible.value = true
}

// WebSocket 实时更新
let ws = null

const connectWebSocket = () => {
  const token = localStorage.getItem('token')
  const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:'
  const host = location.host
  ws = new WebSocket(`${protocol}//${host}/api/ws?token=${token}`)

  ws.onopen = () => {
    ws.send(JSON.stringify({ action: 'subscribe', room: 'andon' }))
  }

  ws.onmessage = (event) => {
    try {
      const msg = JSON.parse(event.data)
      if (msg.type === 'andon_event_triggered' || msg.type === 'andon_recovered') {
        fetchBoard()
      }
    } catch {}
  }

  ws.onerror = () => {}
  ws.onclose = () => {
    setTimeout(connectWebSocket, 5000)
  }
}

onMounted(() => {
  if (ws) ws.close()
  fetchBoard()
  connectWebSocket()

  if (autoRefresh.value) {
    refreshTimer = setInterval(fetchBoard, 10000)
  }
})

onUnmounted(() => {
  if (ws) ws.close()
  if (refreshTimer) clearInterval(refreshTimer)
})
</script>

<style scoped>
.page-container { padding: 20px; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-title { font-size: 20px; font-weight: 600; margin: 0; }
.header-actions { display: flex; gap: 10px; align-items: center; }

/* 统计卡片 */
.stat-card {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
  text-align: center;
  cursor: pointer;
  border: 2px solid transparent;
  transition: all 0.2s;
}
.stat-card:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
.stat-normal { border-left: 4px solid #52C41A; }
.stat-active { border-left: 4px solid #1890FF; }
.stat-critical { border-left: 4px solid #F5222D; }
.stat-high { border-left: 4px solid #FAAD14; }
.stat-value { font-size: 32px; font-weight: 700; }
.stat-normal .stat-value { color: #52C41A; }
.stat-active .stat-value { color: #1890FF; }
.stat-critical .stat-value { color: #F5222D; }
.stat-high .stat-value { color: #FAAD14; }
.stat-label { color: #666; margin-top: 4px; font-size: 14px; }

/* 看板网格 */
.board-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

.station-card {
  background: #fff;
  border-radius: 10px;
  padding: 16px;
  position: relative;
  border: 2px solid #e8e8e8;
  transition: all 0.3s;
  cursor: pointer;
  min-height: 200px;
}
.station-card.has-event {
  border-color: var(--status-color, #1890ff);
  box-shadow: 0 0 0 2px color-mix(in srgb, var(--status-color) 20%, transparent);
}
.station-card:hover { box-shadow: 0 4px 16px rgba(0,0,0,0.1); transform: translateY(-2px); }

.station-indicator {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 10px;
}
.indicator-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  animation: pulse 2s infinite;
}
@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}
.indicator-label { font-size: 13px; color: #666; }

.station-info { margin-bottom: 12px; }
.station-name { font-size: 16px; font-weight: 600; color: #333; }
.station-code { font-size: 12px; color: #999; }
.station-line { font-size: 12px; color: #bbb; }

.event-badge { position: absolute; top: 12px; right: 12px; }

.event-list { margin-top: 8px; }
.event-item {
  background: color-mix(in srgb, var(--event-color, #ccc) 10%, transparent);
  border-left: 3px solid var(--event-color, #ccc);
  padding: 6px 8px;
  border-radius: 4px;
  margin-bottom: 6px;
}
.event-header { display: flex; justify-content: space-between; font-size: 12px; }
.event-type { font-weight: 600; }
.event-severity { font-size: 11px; padding: 1px 4px; border-radius: 3px; }
.sev-critical, .sev-high { background: #F5222D; color: #fff; }
.sev-medium { background: #FAAD14; color: #fff; }
.sev-low { background: #52C41A; color: #fff; }
.event-time { font-size: 11px; color: #888; margin-top: 4px; display: flex; align-items: center; gap: 3px; }

.station-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px dashed #eee;
}
.trigger-btn {
  font-size: 11px;
  padding: 2px 8px;
  color: var(--btn-color, #666);
  border-color: var(--btn-color, #666);
}

/* 抽屉样式 */
.drawer-stats { margin-bottom: 16px; }
.drawer-stat {
  background: #f5f7fa;
  border-radius: 6px;
  padding: 12px;
  text-align: center;
}
.drawer-stat-value { font-size: 24px; font-weight: 700; }
.drawer-stat-label { font-size: 12px; color: #999; }
.text-danger { color: #F5222D; }
.text-warning { color: #FAAD14; }

.event-detail-list { display: flex; flex-direction: column; gap: 12px; }
.event-detail-item {
  border: 1px solid color-mix(in srgb, var(--event-color, #ccc) 30%, transparent);
  border-left: 4px solid var(--event-color, #ccc);
  border-radius: 6px;
  padding: 12px;
  background: #fafafa;
}
.detail-header { display: flex; gap: 8px; margin-bottom: 8px; }
.detail-body { font-size: 13px; color: #555; }
.detail-body > div { margin-bottom: 2px; }
.detail-footer { display: flex; justify-content: space-between; font-size: 11px; color: #999; margin-top: 8px; }
.detail-actions { display: flex; gap: 8px; margin-top: 8px; }
</style>
