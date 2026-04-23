<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">异常上报</h2>
      <el-button type="danger" @click="handleReport">
        <el-icon><Warning /></el-icon>
        上报异常
      </el-button>
    </div>

    <!-- 统计卡片 -->
    <el-row :gutter="20" style="margin-bottom: 20px">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="异常总数" :value="stats.total">
            <template #prefix>
              <el-icon color="#909399"><Warning /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="待处理" :value="stats.pending">
            <template #prefix>
              <el-icon color="#f56c6c"><Clock /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="处理中" :value="stats.processing">
            <template #prefix>
              <el-icon color="#e6a23c"><Loading /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="已解决" :value="stats.resolved">
            <template #prefix>
              <el-icon color="#67c23a"><CircleCheck /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
    </el-row>

    <!-- 搜索区域 -->
    <el-card class="search-card">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="设备序列号">
          <el-input v-model="searchForm.deviceSerial" placeholder="输入设备序列号" clearable />
        </el-form-item>
        <el-form-item label="异常类型">
          <el-select v-model="searchForm.exceptionType" placeholder="请选择" clearable>
            <el-option label="质量问题" value="quality" />
            <el-option label="设备故障" value="equipment" />
            <el-option label="物料问题" value="material" />
            <el-option label="安全隐患" value="safety" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="严重等级">
          <el-select v-model="searchForm.severity" placeholder="请选择" clearable>
            <el-option label="轻微" value="low" />
            <el-option label="一般" value="medium" />
            <el-option label="严重" value="high" />
            <el-option label="危急" value="critical" />
          </el-select>
        </el-form-item>
        <el-form-item label="处理状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable>
            <el-option label="待处理" value="pending" />
            <el-option label="处理中" value="processing" />
            <el-option label="已解决" value="resolved" />
            <el-option label="已关闭" value="closed" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 异常列表 -->
    <el-card>
      <el-table :data="tableData" v-loading="loading" stripe border>
        <el-table-column prop="device_serial" label="设备序列号" width="150">
          <template #default="{ row }">
            <el-link type="primary">{{ row.device_serial || '-' }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="exception_type_name" label="异常类型" width="100">
          <template #default="{ row }">
            <el-tag :type="getTypeColor(row.exception_type)" size="small">
              {{ row.exception_type_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="severity_name" label="严重等级" width="100">
          <template #default="{ row }">
            <el-tag :type="getSeverityColor(row.severity)" size="small">
              {{ row.severity_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="异常描述" min-width="200" show-overflow-tooltip />
        <el-table-column prop="found_time" label="发现时间" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.found_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusColor(row.status)" size="small">
              {{ row.status_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="create_time" label="上报时间" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.create_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="120" align="center">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">详情</el-button>
            <el-button
              v-if="row.status === 'pending'"
              type="warning"
              link
              @click="handleProcess(row)"
            >
              处理
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next"
        @size-change="handleSizeChange"
        @current-change="handlePageChange"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <!-- 上报对话框 -->
    <el-dialog v-model="reportDialogVisible" title="上报异常" width="600px">
      <el-form ref="reportFormRef" :model="reportForm" :rules="rules" label-width="100px">
        <el-form-item label="设备序列号">
          <el-input v-model="reportForm.device_serial" placeholder="输入设备序列号（可选）" />
        </el-form-item>
        <el-form-item label="异常类型" prop="exception_type">
          <el-select v-model="reportForm.exception_type" placeholder="请选择" style="width: 100%">
            <el-option label="质量问题" value="quality" />
            <el-option label="设备故障" value="equipment" />
            <el-option label="物料问题" value="material" />
            <el-option label="安全隐患" value="safety" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="严重等级" prop="severity">
          <el-radio-group v-model="reportForm.severity">
            <el-radio label="low">轻微</el-radio>
            <el-radio label="medium">一般</el-radio>
            <el-radio label="high">严重</el-radio>
            <el-radio label="critical">危急</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="发现时间">
          <el-date-picker
            v-model="reportForm.found_time"
            type="datetime"
            placeholder="选择时间"
            format="YYYY-MM-DD HH:mm"
            value-format="YYYY-MM-DDTHH:mm:ss"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="异常描述" prop="description">
          <el-input
            v-model="reportForm.description"
            type="textarea"
            :rows="4"
            placeholder="详细描述异常情况"
          />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="reportForm.remark" type="textarea" :rows="2" placeholder="补充信息" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="reportDialogVisible = false">取消</el-button>
        <el-button type="danger" :loading="submitting" @click="handleSubmitReport">提交</el-button>
      </template>
    </el-dialog>

    <!-- 详情对话框 -->
    <el-dialog v-model="detailDialogVisible" title="异常详情" width="700px">
      <el-descriptions v-if="currentException" :column="2" border>
        <el-descriptions-item label="设备序列号">
          {{ currentException.device_serial || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="异常类型">
          <el-tag :type="getTypeColor(currentException.exception_type)">
            {{ currentException.exception_type_name }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="严重等级">
          <el-tag :type="getSeverityColor(currentException.severity)">
            {{ currentException.severity_name }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="处理状态">
          <el-tag :type="getStatusColor(currentException.status)">
            {{ currentException.status_name }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="发现时间">
          {{ formatDateTime(currentException.found_time) }}
        </el-descriptions-item>
        <el-descriptions-item label="上报时间">
          {{ formatDateTime(currentException.create_time) }}
        </el-descriptions-item>
        <el-descriptions-item label="异常描述" :span="2">
          {{ currentException.description }}
        </el-descriptions-item>
        <el-descriptions-item label="处理方案" :span="2">
          {{ currentException.solution || '暂无' }}
        </el-descriptions-item>
        <el-descriptions-item label="处理时间" :span="2">
          {{ formatDateTime(currentException.handled_time) || '未处理' }}
        </el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">
          {{ currentException.remark || '-' }}
        </el-descriptions-item>
      </el-descriptions>
      <template #footer>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
        <el-button
          v-if="currentException?.status === 'pending'"
          type="warning"
          @click="handleProcess(currentException); detailDialogVisible = false"
        >
          处理
        </el-button>
      </template>
    </el-dialog>

    <!-- 处理对话框 -->
    <el-dialog v-model="processDialogVisible" title="处理异常" width="600px">
      <el-form ref="processFormRef" :model="processForm" label-width="100px">
        <el-form-item label="处理状态">
          <el-select v-model="processForm.status" placeholder="请选择" style="width: 100%">
            <el-option label="处理中" value="processing" />
            <el-option label="已解决" value="resolved" />
            <el-option label="已关闭" value="closed" />
          </el-select>
        </el-form-item>
        <el-form-item label="处理方案">
          <el-input
            v-model="processForm.solution"
            type="textarea"
            :rows="4"
            placeholder="填写处理方案和结果"
          />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="processForm.remark" type="textarea" :rows="2" placeholder="补充信息" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="processDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="processing" @click="handleSubmitProcess">提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Warning, Clock, Loading, CircleCheck } from '@element-plus/icons-vue'
import exceptionApi from '@/api/exception'
import { formatDateTime } from '@/utils'

const loading = ref(false)
const tableData = ref([])
const stats = reactive({
  total: 0,
  pending: 0,
  processing: 0,
  resolved: 0
})
const searchForm = reactive({
  deviceSerial: '',
  exceptionType: '',
  severity: '',
  status: ''
})
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const reportDialogVisible = ref(false)
const detailDialogVisible = ref(false)
const processDialogVisible = ref(false)
const submitting = ref(false)
const processing = ref(false)
const currentException = ref(null)
const reportFormRef = ref(null)
const processFormRef = ref(null)

const reportForm = reactive({
  device_serial: '',
  exception_type: '',
  severity: 'medium',
  found_time: '',
  description: '',
  remark: ''
})

const processForm = reactive({
  status: 'processing',
  solution: '',
  remark: ''
})

const rules = {
  exception_type: [
    { required: true, message: '请选择异常类型', trigger: 'change' }
  ],
  severity: [
    { required: true, message: '请选择严重等级', trigger: 'change' }
  ],
  description: [
    { required: true, message: '请填写异常描述', trigger: 'blur' }
  ]
}

// 获取颜色
const getTypeColor = (type) => {
  const colors = {
    'quality': 'danger',
    'equipment': 'warning',
    'material': 'info',
    'safety': 'danger',
    'other': ''
  }
  return colors[type] || ''
}

const getSeverityColor = (severity) => {
  const colors = {
    'low': 'info',
    'medium': 'warning',
    'high': 'danger',
    'critical': 'danger'
  }
  return colors[severity] || ''
}

const getStatusColor = (status) => {
  const colors = {
    'pending': 'danger',
    'processing': 'warning',
    'resolved': 'success',
    'closed': 'info'
  }
  return colors[status] || ''
}

// 获取统计数据
const fetchStats = async () => {
  try {
    const res = await exceptionApi.stats()
    Object.assign(stats, res)
  } catch (error) {
    console.error('Fetch stats failed:', error)
  }
}

// 获取列表
const fetchData = async () => {
  loading.value = true
  try {
    const res = await exceptionApi.list({
      device_serial: searchForm.deviceSerial || undefined,
      exception_type: searchForm.exceptionType || undefined,
      severity: searchForm.severity || undefined,
      status: searchForm.status || undefined,
      page: pagination.page,
      page_size: pagination.pageSize
    })
    tableData.value = res.list || []
    pagination.total = res.pagination?.total || 0
  } catch (error) {
    console.error('Fetch data failed:', error)
  } finally {
    loading.value = false
  }
}

// 搜索
const handleSearch = () => {
  pagination.page = 1
  fetchData()
}

// 重置
const handleReset = () => {
  searchForm.deviceSerial = ''
  searchForm.exceptionType = ''
  searchForm.severity = ''
  searchForm.status = ''
  handleSearch()
}

// 分页
const handleSizeChange = (val) => {
  pagination.pageSize = val
  fetchData()
}

const handlePageChange = (val) => {
  pagination.page = val
  fetchData()
}

// 上报
const handleReport = () => {
  reportForm.device_serial = ''
  reportForm.exception_type = ''
  reportForm.severity = 'medium'
  reportForm.found_time = ''
  reportForm.description = ''
  reportForm.remark = ''
  reportDialogVisible.value = true
}

// 提交上报
const handleSubmitReport = async () => {
  const valid = await reportFormRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    await exceptionApi.create(reportForm)
    ElMessage.success('异常已上报')
    reportDialogVisible.value = false
    fetchData()
    fetchStats()
  } catch (error) {
    console.error('Submit failed:', error)
    ElMessage.error(error.message || '提交失败')
  } finally {
    submitting.value = false
  }
}

// 详情
const handleView = async (row) => {
  try {
    currentException.value = await exceptionApi.detail(row.id)
    detailDialogVisible.value = true
  } catch (error) {
    console.error('Fetch detail failed:', error)
  }
}

// 处理
const handleProcess = (row) => {
  processForm.status = 'processing'
  processForm.solution = ''
  processForm.remark = ''
  currentException.value = row
  processDialogVisible.value = true
}

// 提交处理
const handleSubmitProcess = async () => {
  if (!processForm.solution) {
    ElMessage.warning('请填写处理方案')
    return
  }

  processing.value = true
  try {
    await exceptionApi.handle({
      id: currentException.value.id,
      ...processForm
    })
    ElMessage.success('处理完成')
    processDialogVisible.value = false
    fetchData()
    fetchStats()
  } catch (error) {
    console.error('Process failed:', error)
    ElMessage.error(error.message || '处理失败')
  } finally {
    processing.value = false
  }
}

onMounted(() => {
  fetchData()
  fetchStats()
})
</script>

<style scoped>
.search-card {
  margin-bottom: 20px;
}

.stat-card {
  text-align: center;
}
</style>
