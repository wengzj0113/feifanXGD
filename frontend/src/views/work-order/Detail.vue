<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">工单详情</h2>
      <div>
        <el-button @click="handleBack">返回</el-button>
        <el-button v-if="detail.status === 0" type="primary" @click="handleIssue">下发工单</el-button>
      </div>
    </div>

    <el-card v-loading="loading">
      <!-- 基本信息 -->
      <el-descriptions :column="3" border>
        <el-descriptions-item label="工单编号">
          {{ detail.wo_code }}
        </el-descriptions-item>
        <el-descriptions-item label="设备序列号">
          {{ detail.device_serial }}
        </el-descriptions-item>
        <el-descriptions-item label="客户名称">
          {{ detail.customer_name }}
        </el-descriptions-item>
        <el-descriptions-item label="设备类型">
          {{ getDeviceTypeName(detail.device_type) }}
        </el-descriptions-item>
        <el-descriptions-item label="生产类型">
          <el-tag v-if="detail.production_type === 'MTO'" type="warning" size="small">MTO 按单生产</el-tag>
          <el-tag v-else-if="detail.production_type === 'MTS'" type="success" size="small">MTS 备库生产</el-tag>
          <el-tag v-else type="info" size="small">ATO 配单生产</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="批次号">
          {{ detail.batch_no || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="计划数量">
          {{ detail.quantity }}
        </el-descriptions-item>
        <el-descriptions-item label="优先级">
          <el-tag :type="detail.priority === 1 ? 'danger' : detail.priority === 2 ? 'warning' : detail.priority === 3 ? 'warning' : 'info'" size="small">
            {{ getPriorityLabel(detail.priority) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getStatusType(detail.status)" size="small">
            {{ getStatusName(detail.status) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="计划工期">
          {{ detail.plan_start_date || '-' }} 至 {{ detail.plan_end_date || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="实际开始">
          {{ detail.actual_start_date || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="完成时间">
          {{ detail.complete_time || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="创建人">
          {{ detail.creator_name || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="创建时间">
          {{ detail.create_time }}
        </el-descriptions-item>
        <el-descriptions-item label="备注" :span="3">
          {{ detail.remark || '-' }}
        </el-descriptions-item>
      </el-descriptions>

      <el-divider />

      <!-- 工序进度 -->
      <div class="section-header">
        <h3>工序进度</h3>
        <el-tag type="info" size="small">
          共 {{ detail.processes?.length || 0 }} 道工序
        </el-tag>
      </div>
      <el-steps :active="currentProcessIndex" finish-status="success" style="margin-bottom: 20px">
        <el-step v-for="proc in detail.processes" :key="proc.id" :title="proc.process_name">
          <template #description>
            <div style="font-size: 12px">
              <span v-if="proc.status === 2" style="color: #67C23A">已完成</span>
              <span v-else-if="proc.status === 1" style="color: #E6A23C">进行中</span>
              <span v-else style="color: #909399">未开始</span>
              <div v-if="proc.operator_name" style="color: #909399">{{ proc.operator_name }}</div>
            </div>
          </template>
        </el-step>
      </el-steps>

      <el-table :data="detail.processes" border style="margin-bottom: 20px">
        <el-table-column prop="process_order" label="序号" width="60" />
        <el-table-column prop="process_name" label="工序名称" width="140" />
        <el-table-column prop="status_name" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getProcessStatusType(row.status)" size="small">
              {{ row.status_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="operator_name" label="操作员" width="100">
          <template #default="{ row }">
            {{ row.operator_name || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="start_time" label="实际开始" width="160" />
        <el-table-column prop="end_time" label="实际完成" width="160" />
        <el-table-column label="单品进度" width="120">
          <template #default="{ row }">
            <span v-if="row.wo_item_count">
              {{ row.wo_item_completed || 0 }} / {{ row.wo_item_count }}
            </span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template #default="{ row }">
            <el-button
              v-if="row.status === 0"
              type="primary"
              link
              size="small"
              @click="handleStartProcess(row)"
            >
              开始
            </el-button>
            <el-button
              v-if="row.status === 1"
              type="success"
              link
              size="small"
              @click="handleFinishProcess(row)"
            >
              完成
            </el-button>
            <el-button
              v-if="row.status === 1"
              type="danger"
              link
              size="small"
              @click="handleExceptionProcess(row)"
            >
              异常
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-divider />

      <!-- 单品追溯 (MTO/ATO 模式) -->
      <div class="section-header">
        <h3>单品追溯</h3>
        <div>
          <el-tag v-if="detail.production_type === 'MTS'" type="info" size="small">
            批次模式 · {{ detail.items?.length || 0 }} 个批次项
          </el-tag>
          <el-tag v-else type="warning" size="small">
            单品模式 · {{ detail.items?.length || 0 }} 件
          </el-tag>
          <el-button v-if="detail.production_type !== 'MTS'" type="primary" link size="small" @click="handleAddItem" style="margin-left: 8px">
            + 追加单品
          </el-button>
        </div>
      </div>

      <el-table :data="detail.items" border style="margin-bottom: 16px" v-if="detail.items?.length">
        <el-table-column prop="serial_no" label="序列号" width="180" />
        <el-table-column prop="status_name" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getItemStatusType(row.status)" size="small">
              {{ row.status_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="quantity" label="数量" width="80" />
        <el-table-column prop="batch_no" label="批次号" width="120">
          <template #default="{ row }">
            {{ row.batch_no || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="current_process_order" label="当前工序" width="100">
          <template #default="{ row }">
            {{ getProcessName(row.current_process_order) }}
          </template>
        </el-table-column>
        <el-table-column prop="operator_name" label="操作员" width="100">
          <template #default="{ row }">
            {{ row.operator_name || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="start_time" label="开始时间" width="160" />
        <el-table-column prop="complete_time" label="完成时间" width="160" />
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleTraceItem(row)">
              追溯
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-empty v-else description="暂无单品数据" :image-size="60" />

      <el-divider />

      <!-- 调试记录 -->
      <div class="section-header">
        <h3>调试记录</h3>
      </div>
      <el-table :data="detail.debug_records" v-if="detail.debug_records?.length" border>
        <el-table-column prop="debug_type" label="调试类型" width="120">
          <template #default="{ row }">
            {{ getDebugTypeName(row.debug_type) }}
          </template>
        </el-table-column>
        <el-table-column prop="debug_time" label="调试时间" width="160" />
        <el-table-column prop="debug_result" label="结果" width="100">
          <template #default="{ row }">
            <el-tag :type="getDebugResultTagType(row.debug_result)" size="small">
              {{ getDebugResultName(row.debug_result) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" />
      </el-table>
      <el-empty v-else description="暂无调试记录" :image-size="60" />
    </el-card>

    <!-- 追溯单品对话框 -->
    <el-dialog v-model="traceDialogVisible" title="单品追溯详情" width="700px">
      <el-descriptions v-if="traceData.item" :column="2" border size="small">
        <el-descriptions-item label="序列号" :span="2">
          <b>{{ traceData.item.serial_no }}</b>
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="getItemStatusType(traceData.item.status)" size="small">
            {{ traceData.item.status_name }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="批次号">
          {{ traceData.item.batch_no || '-' }}
        </el-descriptions-item>
      </el-descriptions>

      <el-divider content-position="left">工序执行记录</el-divider>
      <el-table :data="traceData.process_records" border size="small" v-if="traceData.process_records?.length">
        <el-table-column prop="process_id" label="工序ID" width="80" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getProcessStatusType(row.status)" size="small">{{ row.status_name }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="good_qty" label="良品数" width="80" />
        <el-table-column prop="bad_qty" label="不良数" width="80" />
        <el-table-column prop="bad_reason" label="不良原因" width="120" />
        <el-table-column prop="start_time" label="开始时间" width="160" />
        <el-table-column prop="end_time" label="结束时间" width="160" />
        <el-table-column prop="operator_name" label="操作员" width="100" />
      </el-table>
      <el-empty v-else description="暂无工序记录" :image-size="40" />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { workOrderApi } from '@/api/workOrder'
import { useDictStore } from '@/stores/dict'

const route = useRoute()
const router = useRouter()
const dictStore = useDictStore()

const loading = ref(false)
const detail = ref({})
const traceDialogVisible = ref(false)
const traceData = ref({ item: null, process_records: [] })

const getDeviceTypeName = (type) => dictStore.getDeviceTypeName(type)
const getStatusName = (status) => dictStore.getWorkOrderStatusName(status)
const getStatusType = (status) => dictStore.getWorkOrderStatusType(status)
const getProcessStatusType = (status) => status === 2 ? 'success' : status === 1 ? 'warning' : status === 3 ? 'danger' : 'info'
const getDebugResultName = (result) => dictStore.getDebugResultName(result)
const getDebugResultTagType = (result) => result === 'pass' ? 'success' : result === 'fail' ? 'danger' : 'warning'
const getDebugTypeName = (type) => {
  const m = { initial: '初调', aging: '老化测试', fine: '精调', check: '校验' }
  return m[type] || type
}
const getPriorityLabel = (priority) => {
  if (priority === 1) return '紧急'
  if (priority === 2) return '高'
  if (priority === 3) return '中'
  if (priority === 4) return '低'
  return '最低'
}
const getItemStatusType = (status) => status === 2 ? 'success' : status === 1 ? 'warning' : status === 3 ? 'danger' : 'info'

const getProcessName = (order) => {
  if (!detail.value.processes || !order) return '-'
  const proc = detail.value.processes.find(p => p.process_order === order)
  return proc ? proc.process_name : '-'
}

const currentProcessIndex = computed(() => {
  if (!detail.value.processes) return 0
  const idx = detail.value.processes.findIndex(p => p.status !== 2)
  return idx === -1 ? detail.value.processes.length : idx
})

const fetchDetail = async () => {
  loading.value = true
  try {
    detail.value = await workOrderApi.detail(route.params.id)
  } catch (error) {
    console.error('Fetch detail failed:', error)
  } finally {
    loading.value = false
  }
}

const handleIssue = async () => {
  try {
    await ElMessageBox.confirm('确认下发此工单？下发后将进入生产流程。', '下发确认', {
      confirmButtonText: '确认下发',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await workOrderApi.issue({ wo_id: detail.value.id })
    ElMessage.success('工单已下发')
    fetchDetail()
  } catch (error) {
    if (error !== 'cancel') console.error('Issue failed:', error)
  }
}

const handleStartProcess = async (row) => {
  try {
    await workOrderApi.updateProcessStatus({
      process_id: row.id,
      status: 1
    })
    ElMessage.success('工序已开始')
    fetchDetail()
  } catch (error) {
    console.error('Start process failed:', error)
  }
}

const handleFinishProcess = async (row) => {
  try {
    await workOrderApi.updateProcessStatus({
      process_id: row.id,
      status: 2
    })
    ElMessage.success('工序已完成')
    fetchDetail()
  } catch (error) {
    console.error('Finish process failed:', error)
  }
}

const handleExceptionProcess = async (row) => {
  try {
    await ElMessageBox.confirm('确认将此工序标记为异常？', '异常确认', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await workOrderApi.updateProcessStatus({
      process_id: row.id,
      status: 3
    })
    ElMessage.success('已标记为异常')
    fetchDetail()
  } catch (error) {
    if (error !== 'cancel') console.error('Exception process failed:', error)
  }
}

const handleAddItem = async () => {
  try {
    const { value } = await ElMessageBox.prompt('请输入要追加的单品数量', '追加单品', {
      confirmButtonText: '确认',
      cancelButtonText: '取消',
      inputPattern: /^[1-9]\d*$/,
      inputErrorMessage: '请输入正整数'
    })
    const count = parseInt(value)
    for (let i = 0; i < count; i++) {
      await workOrderApi.createItem({ wo_id: detail.value.id })
    }
    ElMessage.success(`成功追加 ${count} 件单品`)
    fetchDetail()
  } catch (error) {
    if (error !== 'cancel') console.error('Add item failed:', error)
  }
}

const handleTraceItem = async (row) => {
  try {
    const data = await workOrderApi.traceItem(row.serial_no)
    traceData.value = data
    traceDialogVisible.value = true
  } catch (error) {
    console.error('Trace item failed:', error)
  }
}

const handleBack = () => {
  router.back()
}

onMounted(() => {
  fetchDetail()
})
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}
.section-header h3 {
  margin: 0;
}
</style>
