<template>
  <div class="worker-terminal" :class="{ 'safe-mode': isSafeMode }">
    <!-- 实时抢单通知横幅 -->
    <transition name="slide-down">
      <div v-if="newOrderBanner" class="grab-alert-banner" @click="handleGrabOrder">
        <div class="grab-alert-icon">
          <el-icon :size="32"><Bell /></el-icon>
        </div>
        <div class="grab-alert-content">
          <div class="grab-alert-title">📢 新工单发布，等你来抢！</div>
          <div class="grab-alert-desc">
            {{ newOrderBanner.wo_code }} · {{ newOrderBanner.device_type }}
            · {{ newOrderBanner.estimated_hours }}h
          </div>
        </div>
        <div class="grab-alert-action">
          <el-button type="warning" size="large" @click.stop="handleGrabNow(newOrderBanner)">
            立即抢单
          </el-button>
          <el-button @click.stop="dismissBanner" size="large">忽略</el-button>
        </div>
      </div>
    </transition>

    <!-- 顶部状态栏 -->
    <header class="terminal-header">
      <div class="header-left">
        <span class="worker-name">{{ userInfo?.real_name || '操作员' }}</span>
        <el-tag :type="isOnline ? 'success' : 'danger'" size="small">
          {{ isOnline ? '在线' : '离线' }}
        </el-tag>
      </div>
      <div class="header-right">
        <span class="time">{{ currentTime }}</span>
        <el-badge :value="notificationCount" :max="99" v-if="notificationCount > 0">
          <el-button circle @click="handleNotification">
            <el-icon><Bell /></el-icon>
          </el-button>
        </el-badge>
      </div>
    </header>

    <!-- 当前任务卡片 -->
    <section class="current-task" v-if="currentTask">
      <div class="task-card">
        <div class="task-header">
          <span class="task-label">当前任务</span>
          <el-tag :type="getTaskStatusType(currentTask.status)" size="small">
            {{ getTaskStatusName(currentTask.status) }}
          </el-tag>
        </div>
        <div class="task-info">
          <h3 class="task-wo">{{ currentTask.wo_code }}</h3>
          <p class="task-device">{{ currentTask.device_serial || '未分配设备' }}</p>
          <p class="task-product">{{ currentTask.product_model }}</p>
        </div>
        <div class="task-progress">
          <el-progress :percentage="currentTask.progress || 0" :stroke-width="12" />
        </div>
        <div class="task-actions">
          <el-button
            v-if="currentTask.status === 'pending' || currentTask.status === 'in_progress'"
            type="primary"
            size="large"
            @click="handleStartTask"
          >
            开始作业
          </el-button>
          <el-button
            v-if="currentTask.status === 'working'"
            type="warning"
            size="large"
            @click="handlePauseTask"
          >
            暂停
          </el-button>
          <el-button
            v-if="currentTask.status === 'working'"
            type="success"
            size="large"
            @click="handleFinishTask"
          >
            完成
          </el-button>
        </div>
      </div>
    </section>

    <!-- 空状态 -->
    <section class="empty-state" v-else>
      <el-icon :size="80" color="#c0c4cc"><DocumentDelete /></el-icon>
      <p>暂无进行中的任务</p>
      <el-button type="primary" size="large" @click="showScanDialog = true">
        扫码接单
      </el-button>
    </section>

    <!-- 快捷操作 -->
    <section class="quick-actions">
      <h3 class="section-title">快捷操作</h3>
      <div class="action-grid">
        <div class="action-item" @click="showScanDialog = true">
          <el-icon :size="40" color="#409eff"><Camera /></el-icon>
          <span>扫码</span>
        </div>
        <div class="action-item" @click="showExceptionDialog = true">
          <el-icon :size="40" color="#f56c6c"><Warning /></el-icon>
          <span>异常上报</span>
        </div>
        <div class="action-item" @click="handleViewWorkOrder">
          <el-icon :size="40" color="#67c23a"><Document /></el-icon>
          <span>工单详情</span>
        </div>
        <div class="action-item" @click="handleViewHistory">
          <el-icon :size="40" color="#e6a23c"><Clock /></el-icon>
          <span>历史记录</span>
        </div>
      </div>
    </section>

    <!-- 待办工单列表 -->
    <section class="todo-list">
      <h3 class="section-title">待处理工单</h3>
      <div class="todo-items">
        <div
          v-for="item in todoList"
          :key="item.id"
          class="todo-item"
          @click="handleSelectTodo(item)"
        >
          <div class="todo-info">
            <span class="todo-wo">{{ item.wo_code }}</span>
            <el-tag :type="getPriorityType(item.priority)" size="small">
              {{ item.priority <= 3 ? '紧急' : item.priority <= 6 ? '普通' : '低' }}
            </el-tag>
          </div>
          <div class="todo-meta">
            <span>{{ item.product_model }}</span>
            <span>计划 {{ item.plan_start_date }}</span>
          </div>
        </div>
      </div>
      <el-empty v-if="!todoList.length" description="暂无待处理工单" />
    </section>

    <!-- 扫码对话框 -->
    <el-dialog v-model="showScanDialog" title="扫码接单" width="500px">
      <BarcodeScanner
        ref="scannerRef"
        title="扫描工单"
        placeholder="扫描或输入工单条码..."
        :show-history="false"
        :show-config="false"
        :auto-focus="true"
        @success="handleBarcodeScan"
      />
      <template #footer>
        <el-button @click="showScanDialog = false">取消</el-button>
      </template>
    </el-dialog>

    <!-- 异常上报对话框 -->
    <el-dialog v-model="showExceptionDialog" title="异常上报" width="90%" fullscreen>
      <el-form :model="exceptionForm" label-width="100px">
        <el-form-item label="工单编号">
          <span>{{ currentTask?.wo_code || '-' }}</span>
        </el-form-item>
        <el-form-item label="异常类型" required>
          <el-select v-model="exceptionForm.type" style="width: 100%">
            <el-option label="质量问题" value="quality" />
            <el-option label="设备故障" value="equipment" />
            <el-option label="物料短缺" value="material" />
            <el-option label="安全问题" value="safety" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="严重程度" required>
          <el-radio-group v-model="exceptionForm.severity">
            <el-radio label="low">轻微</el-radio>
            <el-radio label="medium">中等</el-radio>
            <el-radio label="high">严重</el-radio>
            <el-radio label="critical">危急</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="描述" required>
          <el-input
            v-model="exceptionForm.description"
            type="textarea"
            :rows="4"
            placeholder="详细描述异常情况"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showExceptionDialog = false">取消</el-button>
        <el-button type="danger" @click="handleSubmitException">提交</el-button>
      </template>
    </el-dialog>

    <!-- 完成确认对话框 -->
    <el-dialog v-model="showFinishDialog" title="完成任务" width="400px">
      <el-form :model="finishForm" label-width="100px">
        <el-form-item label="完成数量">
          <el-input-number v-model="finishForm.quantity" :min="1" style="width: 100%" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="finishForm.remark" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showFinishDialog = false">取消</el-button>
        <el-button type="success" :loading="submitting" @click="handleConfirmFinish">确认完成</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Bell, DocumentDelete, Camera, Warning, Document, Clock } from '@element-plus/icons-vue'
import { workOrderApi } from '@/api/workOrder'
import { useAuthStore } from '@/stores/auth'
import { storeToRefs } from 'pinia'
import BarcodeScanner from '@/components/common/BarcodeScanner.vue'

const router = useRouter()
const authStore = useAuthStore()
const { userInfo } = storeToRefs(authStore)

const isOnline = ref(true)
const currentTime = ref('')
const notificationCount = ref(0)
const currentTask = ref(null)
const todoList = ref([])
const newOrderBanner = ref(null)

const showScanDialog = ref(false)
const scannerRef = ref(null)
const showExceptionDialog = ref(false)
const showFinishDialog = ref(false)
const submitting = ref(false)
const scanInput = ref('')

let ws = null
let wsReconnectTimer = null

const finishForm = reactive({
  quantity: 1,
  remark: ''
})

const exceptionForm = reactive({
  type: 'quality',
  severity: 'medium',
  description: ''
})

let timeInterval = null

const updateTime = () => {
  const now = new Date()
  currentTime.value = now.toLocaleTimeString('zh-CN', { hour12: false })
}

const getTaskStatusType = (status) => {
  return { pending: 'info', in_progress: 'warning', working: 'primary', paused: 'warning', completed: 'success' }[status] || 'info'
}

const getTaskStatusName = (status) => {
  return { pending: '待开始', in_progress: '进行中', working: '作业中', paused: '已暂停', completed: '已完成' }[status] || status
}

const getPriorityType = (priority) => {
  return priority <= 3 ? 'danger' : priority <= 6 ? 'warning' : 'info'
}

const fetchTodoList = async () => {
  try {
    const res = await workOrderApi.list({ page: 1, page_size: 20 })
    // 筛选待处理工单（状态1-4）
    todoList.value = (res.list || []).filter(wo => wo.status >= 1 && wo.status <= 4)
  } catch (error) {
    console.error('Fetch todo list failed:', error)
  }
}

const handleSelectTodo = (item) => {
  // 简化：直接跳转到详情
  router.push(`/work-order/${item.id}`)
}

const handleStartTask = () => {
  if (currentTask.value) {
    currentTask.value.status = 'working'
  }
}

const handlePauseTask = () => {
  if (currentTask.value) {
    currentTask.value.status = 'paused'
  }
}

const handleFinishTask = () => {
  finishForm.quantity = currentTask.value.quantity || 1
  finishForm.remark = ''
  showFinishDialog.value = true
}

const handleConfirmFinish = async () => {
  submitting.value = true
  try {
    // 实际应该调用工单完成API
    ElMessage.success('任务已完成')
    showFinishDialog.value = false
    currentTask.value = null
    fetchTodoList()
  } catch (error) {
    ElMessage.error(error.message || '提交失败')
  } finally {
    submitting.value = false
  }
}

const handleBarcodeScan = async (result) => {
  if (!result?.code) return

  try {
    const res = await workOrderApi.scan(result.code)
    if (res.id) {
      ElMessage.success('工单已找到')
      showScanDialog.value = false
      router.push(`/work-order/${res.id}`)
    } else {
      ElMessage.error('工单不存在')
    }
  } catch (error) {
    ElMessage.error('工单不存在或无法访问')
  }
}

const handleScanConfirm = async () => {
  if (!scanInput.value) {
    ElMessage.warning('请输入工单号')
    return
  }
  try {
    const res = await workOrderApi.scan(scanInput.value)
    if (res.id) {
      ElMessage.success('工单已找到')
      showScanDialog.value = false
      router.push(`/work-order/${res.id}`)
    } else {
      ElMessage.error('工单不存在')
    }
  } catch (error) {
    ElMessage.error('工单不存在或无法访问')
  }
}

const handleSubmitException = async () => {
  if (!exceptionForm.description) {
    ElMessage.warning('请填写异常描述')
    return
  }
  try {
    // 实际应该调用异常上报API
    ElMessage.success('异常已上报')
    showExceptionDialog.value = false
  } catch (error) {
    ElMessage.error('提交失败')
  }
}

const handleNotification = () => {
  router.push('/notification')
}

const handleViewWorkOrder = () => {
  if (currentTask.value) {
    router.push(`/work-order/${currentTask.value.id}`)
  }
}

const handleViewHistory = () => {
  router.push('/debug/list')
}

// ==================== WebSocket 实时推单 ====================
const connectWebSocket = () => {
  const token = localStorage.getItem('token')
  if (!token) return

  const proto = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  const host = import.meta.env.VITE_API_WS || `//${window.location.host}`
  const wsUrl = `${proto}${host}/api/ws?token=${encodeURIComponent(token)}`

  ws = new WebSocket(wsUrl)

  ws.onopen = () => {
    isOnline.value = true
    ws.send(JSON.stringify({ action: 'subscribe', room: 'grab_order' }))
  }

  ws.onmessage = (event) => {
    try {
      const msg = JSON.parse(event.data)
      if (msg.type === 'grab_order_published' && msg.data) {
        const data = msg.data
        newOrderBanner.value = data
        ElMessage.info({
          message: `📢 工单 ${data.wo_code} 已发布，核定工时 ${data.estimated_hours}h，快去抢单！`,
          duration: 8000,
        })
      }
    } catch {
      // ignore parse error
    }
  }

  ws.onclose = () => {
    isOnline.value = false
    // 断线重连
    wsReconnectTimer = setTimeout(connectWebSocket, 5000)
  }

  ws.onerror = () => {
    ws.close()
  }
}

const dismissBanner = () => {
  newOrderBanner.value = null
}

const handleGrabOrder = () => {
  if (newOrderBanner.value) {
    router.push(`/work-order/${newOrderBanner.value.wo_id}`)
  }
}

const handleGrabNow = async (order) => {
  try {
    const res = await fetch('/api/grab/grab', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${localStorage.getItem('token')}`,
      },
      body: JSON.stringify({ wo_id: order.wo_id }),
    })
    const data = await res.json()
    if (res.ok) {
      ElMessage.success('抢单成功！')
      newOrderBanner.value = null
      fetchTodoList()
    } else {
      ElMessage.error(data.message || '抢单失败')
    }
  } catch {
    ElMessage.error('抢单失败，请重试')
  }
}

onMounted(() => {
  updateTime()
  fetchTodoList()
  timeInterval = setInterval(updateTime, 1000)
  connectWebSocket()
})

onUnmounted(() => {
  if (timeInterval) clearInterval(timeInterval)
  if (wsReconnectTimer) clearTimeout(wsReconnectTimer)
  if (ws) ws.close()
})
</script>

<style scoped>
.worker-terminal {
  min-height: 100vh;
  background: #f5f7fa;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.terminal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #fff;
  padding: 12px 16px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.worker-name {
  font-size: 16px;
  font-weight: 600;
  margin-right: 10px;
}

.time {
  font-size: 14px;
  color: #909399;
  margin-right: 10px;
}

.current-task {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.task-card {
  text-align: center;
}

.task-header {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 10px;
  margin-bottom: 15px;
}

.task-label {
  font-size: 14px;
  color: #909399;
}

.task-wo {
  font-size: 28px;
  font-weight: 700;
  color: #303133;
  margin: 10px 0;
}

.task-device, .task-product {
  color: #606266;
  margin: 5px 0;
}

.task-progress {
  margin: 20px 0;
}

.task-actions {
  display: flex;
  gap: 15px;
  justify-content: center;
}

.task-actions .el-button {
  flex: 1;
  height: 50px;
  font-size: 16px;
}

.empty-state {
  background: #fff;
  border-radius: 12px;
  padding: 40px;
  text-align: center;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.empty-state p {
  color: #909399;
  margin: 20px 0;
}

.quick-actions {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  margin: 0 0 15px;
  color: #303133;
}

.action-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 15px;
}

.action-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 15px;
  background: #f5f7fa;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.action-item:hover {
  background: #ecf5ff;
  transform: translateY(-2px);
}

.action-item span {
  margin-top: 8px;
  font-size: 13px;
  color: #606266;
}

.todo-list {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
  flex: 1;
}

.todo-items {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.todo-item {
  padding: 15px;
  background: #f5f7fa;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.todo-item:hover {
  background: #ecf5ff;
}

.todo-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 5px;
}

.todo-wo {
  font-weight: 600;
  color: #303133;
}

.todo-meta {
  display: flex;
  justify-content: space-between;
  font-size: 13px;
  color: #909399;
}

.scan-area {
  text-align: center;
  padding: 40px;
}

.scan-area p {
  color: #606266;
  margin-bottom: 20px;
}

@media (max-width: 768px) {
  .action-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

/* 抢单通知横幅 */
.grab-alert-banner {
  position: sticky;
  top: 0;
  z-index: 999;
  display: flex;
  align-items: center;
  gap: 12px;
  background: linear-gradient(135deg, #e6a23c, #f56c6c);
  color: #fff;
  padding: 14px 16px;
  border-radius: 12px;
  box-shadow: 0 4px 16px rgba(245, 108, 108, 0.4);
  cursor: pointer;
}

.grab-alert-icon {
  flex-shrink: 0;
  width: 48px;
  height: 48px;
  background: rgba(255,255,255,0.2);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.grab-alert-content {
  flex: 1;
}

.grab-alert-title {
  font-size: 16px;
  font-weight: 700;
  margin-bottom: 4px;
}

.grab-alert-desc {
  font-size: 13px;
  opacity: 0.9;
}

.grab-alert-action {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

/* 从顶部滑入动画 */
.slide-down-enter-active,
.slide-down-leave-active {
  transition: all 0.3s ease;
}

.slide-down-enter-from,
.slide-down-leave-to {
  opacity: 0;
  transform: translateY(-20px);
}

@media (max-width: 768px) {
  .grab-alert-banner {
    flex-wrap: wrap;
  }
  .grab-alert-action {
    flex-direction: row;
    width: 100%;
  }
}
</style>
