<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">齐套性检查</h2>
      <div class="header-actions">
        <el-button type="primary" @click="handleSearch">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>
    </div>

    <!-- 搜索工单 -->
    <el-card style="margin-bottom: 20px">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="工单编号">
          <el-input v-model="searchForm.wo_code" placeholder="输入工单编号" clearable style="width: 200px" />
        </el-form-item>
        <el-form-item label="设备序列号">
          <el-input v-model="searchForm.device_serial" placeholder="输入设备序列号" clearable style="width: 200px" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部" clearable style="width: 150px">
            <el-option label="待下发" :value="1" />
            <el-option label="生产中" :value="2" />
            <el-option label="采购中" :value="3" />
            <el-option label="待调试" :value="4" />
            <el-option label="待验收" :value="5" />
            <el-option label="已完成" :value="6" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 齐套检查面板 -->
    <el-row :gutter="20" v-if="currentWo">
      <el-col :span="16">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>工单信息</span>
              <el-tag :type="getWoStatusType(currentWo.status)">
                {{ getWoStatusName(currentWo.status) }}
              </el-tag>
            </div>
          </template>
          <el-descriptions :column="3" border>
            <el-descriptions-item label="工单编号">{{ currentWo.wo_code }}</el-descriptions-item>
            <el-descriptions-item label="设备序列号">{{ currentWo.device_serial || '-' }}</el-descriptions-item>
            <el-descriptions-item label="产品型号">{{ currentWo.product_model || '-' }}</el-descriptions-item>
            <el-descriptions-item label="数量">{{ currentWo.quantity }}台</el-descriptions-item>
            <el-descriptions-item label="计划开始">{{ currentWo.plan_start_date || '-' }}</el-descriptions-item>
            <el-descriptions-item label="计划结束">{{ currentWo.plan_end_date || '-' }}</el-descriptions-item>
          </el-descriptions>

          <el-divider />

          <!-- 齐套状态 -->
          <div class="kit-status">
            <el-result
              :icon="checkResult.is_complete ? 'success' : 'warning'"
              :title="checkResult.is_complete ? '物料齐套' : '物料不齐套'"
            >
              <template #sub-title>
                <div class="status-detail">
                  <span>可用物料: {{ checkResult.total_available }}</span>
                  <span class="separator">|</span>
                  <span>缺少物料: {{ checkResult.total_shortage }}</span>
                </div>
              </template>
              <template #extra>
                <el-button type="primary" @click="handleRecordCheck">记录检查结果</el-button>
              </template>
            </el-result>
          </div>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card>
          <template #header>
            <span>统计信息</span>
          </template>
          <el-row :gutter="10">
            <el-col :span="12">
              <div class="stat-item">
                <div class="stat-label">可用物料</div>
                <div class="stat-value success">{{ checkResult.total_available }}</div>
              </div>
            </el-col>
            <el-col :span="12">
              <div class="stat-item">
                <div class="stat-label">缺少物料</div>
                <div class="stat-value danger">{{ checkResult.total_shortage }}</div>
              </div>
            </el-col>
          </el-row>
        </el-card>

        <el-card style="margin-top: 20px">
          <template #header>
            <span>快速操作</span>
          </template>
          <div class="quick-actions">
            <el-button type="primary" plain @click="handleRecordCheck" style="width: 100%; margin-bottom: 10px">
              <el-icon><Document /></el-icon>
              记录检查
            </el-button>
            <el-button type="info" plain @click="handleViewHistory" style="width: 100%">
              <el-icon><Clock /></el-icon>
              查看历史
            </el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 物料明细 -->
    <el-card v-if="currentWo" style="margin-top: 20px">
      <template #header>
        <div class="card-header">
          <span>物料明细</span>
          <el-button type="primary" link @click="fetchCheckResult">
            <el-icon><Refresh /></el-icon>
            刷新
          </el-button>
        </div>
      </template>

      <el-tabs v-model="activeTab">
        <el-tab-pane label="可用物料" name="available">
          <el-table :data="checkResult.available_parts || []" stripe border>
            <el-table-column prop="part_code" label="物料编码" width="150" />
            <el-table-column prop="part_name" label="物料名称" min-width="200" />
            <el-table-column prop="required" label="需求数量" width="100" align="center" />
            <el-table-column prop="available" label="可用数量" width="100" align="center">
              <template #default="{ row }">
                <el-tag type="success">{{ row.available }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="状态" width="100" align="center">
              <template #default="{ row }">
                <el-tag type="success">充足</el-tag>
              </template>
            </el-table-column>
          </el-table>
          <el-empty v-if="!checkResult.available_parts?.length" description="暂无可用物料" />
        </el-tab-pane>

        <el-tab-pane label="缺少物料" name="unavailable">
          <el-table :data="checkResult.unavailable_parts || []" stripe border>
            <el-table-column prop="part_code" label="物料编码" width="150" />
            <el-table-column prop="part_name" label="物料名称" min-width="200" />
            <el-table-column prop="required" label="需求数量" width="100" align="center" />
            <el-table-column prop="available" label="可用数量" width="100" align="center">
              <template #default="{ row }">
                <el-tag type="danger">{{ row.available }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="pending" label="在途数量" width="100" align="center">
              <template #default="{ row }">
                <el-tag type="warning">{{ row.pending || 0 }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="shortage" label="缺口数量" width="100" align="center">
              <template #default="{ row }">
                <el-tag type="danger" v-if="row.shortage > 0">{{ row.shortage }}</el-tag>
                <span v-else>-</span>
              </template>
            </el-table-column>
            <el-table-column label="状态" width="100" align="center">
              <template #default="{ row }">
                <el-tag type="danger">短缺</el-tag>
              </template>
            </el-table-column>
          </el-table>
          <el-empty v-if="!checkResult.unavailable_parts?.length" description="暂无缺少物料" />
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <!-- 工单列表 -->
    <el-card>
      <template #header>
        <span>工单列表</span>
      </template>
      <el-table :data="woList" v-loading="loading" stripe border @row-click="handleSelectWo">
        <el-table-column prop="wo_code" label="工单编号" width="150">
          <template #default="{ row }">
            <el-link type="primary" @click.stop="handleSelectWo(row)">
              {{ row.wo_code }}
            </el-link>
          </template>
        </el-table-column>
        <el-table-column prop="device_serial" label="设备序列号" width="150" />
        <el-table-column prop="product_model" label="产品型号" min-width="150" />
        <el-table-column prop="quantity" label="数量" width="80" align="center" />
        <el-table-column prop="status" label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getWoStatusType(row.status)">
              {{ getWoStatusName(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="plan_start_date" label="计划开始" width="120" />
        <el-table-column prop="plan_end_date" label="计划结束" width="120" />
        <el-table-column label="操作" width="120" align="center">
          <template #default="{ row }">
            <el-button type="primary" link @click.stop="handleSelectWo(row)">
              检查齐套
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

    <!-- 记录检查对话框 -->
    <el-dialog v-model="recordVisible" title="记录齐套检查" width="500px">
      <el-form ref="recordFormRef" :model="recordForm" :rules="recordRules" label-width="100px">
        <el-form-item label="工单编号">
          <span>{{ currentWo?.wo_code }}</span>
        </el-form-item>
        <el-form-item label="齐套状态">
          <el-tag :type="checkResult.is_complete ? 'success' : 'danger'" size="large">
            {{ checkResult.is_complete ? '齐套' : '不齐套' }}
          </el-tag>
        </el-form-item>
        <el-form-item label="缺少物料">
          <span>{{ checkResult.total_shortage }} 种</span>
        </el-form-item>
        <el-form-item label="备注" prop="remark">
          <el-input v-model="recordForm.remark" type="textarea" :rows="3" placeholder="输入备注信息" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="recordVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmitRecord">提交</el-button>
      </template>
    </el-dialog>

    <!-- 历史记录对话框 -->
    <el-dialog v-model="historyVisible" title="齐套检查历史" width="800px">
      <el-table :data="historyList" stripe border>
        <el-table-column prop="id" label="记录ID" width="80" />
        <el-table-column prop="check_time" label="检查时间" width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.check_time) }}
          </template>
        </el-table-column>
        <el-table-column label="齐套状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 'complete' ? 'success' : 'danger'">
              {{ row.status_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" min-width="200" />
        <el-table-column label="操作" width="150" align="center">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleUpdateStatus(row)">更新</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-empty v-if="!historyList.length" description="暂无检查记录" />
    </el-dialog>

    <!-- 更新状态对话框 -->
    <el-dialog v-model="updateVisible" title="更新齐套状态" width="400px">
      <el-form ref="updateFormRef" :model="updateForm" :rules="updateRules" label-width="100px">
        <el-form-item label="记录ID">
          <span>{{ updateForm.id }}</span>
        </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="updateForm.status">
            <el-radio label="complete">齐套</el-radio>
            <el-radio label="incomplete">不齐套</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="备注" prop="remark">
          <el-input v-model="updateForm.remark" type="textarea" :rows="3" placeholder="输入备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="updateVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmitUpdate">提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Refresh, Document, Clock } from '@element-plus/icons-vue'
import { workOrderApi } from '@/api/workOrder'
import { kitApi } from '@/api/kit'

const loading = ref(false)
const woList = ref([])
const currentWo = ref(null)
const checkResult = ref({})
const activeTab = ref('available')

const searchForm = reactive({
  wo_code: '',
  device_serial: '',
  status: null
})

const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

// 记录对话框
const recordVisible = ref(false)
const recordFormRef = ref(null)
const submitting = ref(false)
const recordForm = reactive({
  remark: ''
})
const recordRules = {}

// 历史对话框
const historyVisible = ref(false)
const historyList = ref([])

// 更新对话框
const updateVisible = ref(false)
const updateFormRef = ref(null)
const updateForm = reactive({
  id: null,
  status: 'complete',
  remark: ''
})
const updateRules = {
  status: [{ required: true, message: '请选择状态', trigger: 'change' }]
}

// 获取工单列表
const fetchWoList = async () => {
  loading.value = true
  try {
    const res = await workOrderApi.list({
      page: pagination.page,
      page_size: pagination.pageSize,
      wo_code: searchForm.wo_code || undefined,
      device_serial: searchForm.device_serial || undefined,
      status: searchForm.status || undefined
    })
    woList.value = res.list || []
    pagination.total = res.pagination?.total || 0
  } catch (error) {
    console.error('Fetch work orders failed:', error)
  } finally {
    loading.value = false
  }
}

// 获取齐套检查结果
const fetchCheckResult = async () => {
  if (!currentWo.value) return
  try {
    const res = await kitApi.check(currentWo.value.id)
    checkResult.value = res
  } catch (error) {
    console.error('Fetch check result failed:', error)
  }
}

// 选择工单
const handleSelectWo = async (row) => {
  currentWo.value = row
  await fetchCheckResult()
}

// 搜索
const handleSearch = () => {
  pagination.page = 1
  fetchWoList()
}

// 重置
const handleReset = () => {
  searchForm.wo_code = ''
  searchForm.device_serial = ''
  searchForm.status = null
  handleSearch()
}

// 分页
const handleSizeChange = (val) => {
  pagination.pageSize = val
  fetchWoList()
}

const handlePageChange = (val) => {
  pagination.page = val
  fetchWoList()
}

// 记录检查
const handleRecordCheck = async () => {
  if (!currentWo.value) {
    ElMessage.warning('请先选择一个工单')
    return
  }
  recordForm.remark = ''
  recordVisible.value = true
}

const handleSubmitRecord = async () => {
  submitting.value = true
  try {
    await kitApi.record({
      wo_id: currentWo.value.id,
      remark: recordForm.remark
    })
    ElMessage.success('检查记录已保存')
    recordVisible.value = false
    handleViewHistory()
  } catch (error) {
    console.error('Record failed:', error)
    ElMessage.error(error.message || '保存失败')
  } finally {
    submitting.value = false
  }
}

// 查看历史
const handleViewHistory = async () => {
  if (!currentWo.value) {
    ElMessage.warning('请先选择一个工单')
    return
  }
  try {
    const res = await kitApi.history(currentWo.value.id)
    historyList.value = res.list || []
    historyVisible.value = true
  } catch (error) {
    console.error('Fetch history failed:', error)
  }
}

// 更新状态
const handleUpdateStatus = (row) => {
  updateForm.id = row.id
  updateForm.status = row.status
  updateForm.remark = row.remark || ''
  updateVisible.value = true
}

const handleSubmitUpdate = async () => {
  const valid = await updateFormRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    await kitApi.updateStatus({
      id: updateForm.id,
      status: updateForm.status,
      remark: updateForm.remark
    })
    ElMessage.success('状态已更新')
    updateVisible.value = false
    handleViewHistory()
  } catch (error) {
    console.error('Update failed:', error)
    ElMessage.error(error.message || '更新失败')
  } finally {
    submitting.value = false
  }
}

// 工具函数
const getWoStatusType = (status) => {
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

const getWoStatusName = (status) => {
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

const formatDateTime = (datetime) => {
  if (!datetime) return '-'
  const d = new Date(datetime)
  return d.toLocaleString('zh-CN')
}

onMounted(() => {
  fetchWoList()
})
</script>

<style scoped>
.page-container {
  min-height: 100%;
}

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

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.kit-status {
  padding: 20px 0;
}

.status-detail {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 10px;
  color: #606266;
}

.separator {
  color: #dcdfe6;
}

.stat-item {
  text-align: center;
  padding: 20px;
  background: #f5f7fa;
  border-radius: 8px;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-bottom: 8px;
}

.stat-value {
  font-size: 28px;
  font-weight: 600;
}

.stat-value.success {
  color: #67c23a;
}

.stat-value.danger {
  color: #f56c6c;
}

.quick-actions {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
</style>
