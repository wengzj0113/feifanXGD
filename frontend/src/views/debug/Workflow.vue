<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">调试工作流</h2>
      <div class="header-actions">
        <el-select v-model="filterStatus" size="default" style="width: 120px; margin-right: 10px" @change="handleSearch">
          <el-option label="全部" :value="''" />
          <el-option label="待整改" value="pending" />
          <el-option label="已合格" value="pass" />
          <el-option label="不合格" value="fail" />
        </el-select>
        <el-button type="primary" @click="handleSearch">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>
    </div>

    <!-- 调试统计 -->
    <el-row :gutter="20" style="margin-bottom: 20px">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="调试总数" :value="stats.total">
            <template #prefix>
              <el-icon color="#409eff"><Setting /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="待整改" :value="stats.pending">
            <template #prefix>
              <el-icon color="#f56c6c"><Clock /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="已合格" :value="stats.pass">
            <template #prefix>
              <el-icon color="#67c23a"><CircleCheck /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <el-statistic title="合格率" :value="stats.total > 0 ? (stats.pass / stats.total * 100).toFixed(1) + '%' : '-'">
            <template #prefix>
              <el-icon color="#e6a23c"><DataLine /></el-icon>
            </template>
          </el-statistic>
        </el-card>
      </el-col>
    </el-row>

    <!-- 调试记录列表 -->
    <el-card>
      <el-table :data="tableData" v-loading="loading" stripe border>
        <el-table-column prop="device_serial" label="设备序列号" width="150">
          <template #default="{ row }">
            <el-link type="primary" @click="handleView(row)">
              {{ row.device_serial || '-' }}
            </el-link>
          </template>
        </el-table-column>
        <el-table-column prop="wo_code" label="工单编号" width="150" />
        <el-table-column prop="debug_type_name" label="调试类型" width="100">
          <template #default="{ row }">
            <el-tag :type="getDebugTypeColor(row.debug_type)">{{ row.debug_type_name }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="debug_time" label="调试时间" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.debug_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="debug_result" label="结果" width="100">
          <template #default="{ row }">
            <el-tag :type="getResultColor(row.debug_result)" size="small">
              {{ row.debug_result_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="debug_problem" label="问题描述" min-width="150" show-overflow-tooltip />
        <el-table-column label="整改状态" width="100">
          <template #default="{ row }">
            <el-tag v-if="row.re_debug_record_id" type="success" size="small">
              已整改
            </el-tag>
            <el-tag v-else-if="row.debug_result === 'pending'" type="warning" size="small">
              待整改
            </el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="check_certificate" label="校验证书" width="120">
          <template #default="{ row }">
            <el-tag v-if="row.check_certificate" type="success" size="small">
              {{ row.check_certificate }}
            </el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="200" align="center">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">详情</el-button>
            <el-button
              v-if="row.debug_result === 'pending' && !row.re_debug_record_id"
              type="warning"
              link
              @click="handleReDebug(row)"
            >
              提交复调
            </el-button>
            <el-button
              v-if="row.debug_result === 'pass'"
              type="success"
              link
              @click="handleGenerateCert(row)"
            >
              生成证书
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

    <!-- 调试详情对话框 -->
    <el-dialog v-model="detailVisible" title="调试详情" width="800px">
      <el-descriptions v-if="currentRecord" :column="2" border>
        <el-descriptions-item label="设备序列号">
          <strong>{{ currentRecord.device_serial || '-' }}</strong>
        </el-descriptions-item>
        <el-descriptions-item label="工单编号">
          {{ currentRecord.wo_code || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="调试类型">
          <el-tag :type="getDebugTypeColor(currentRecord.debug_type)">
            {{ currentRecord.debug_type_name }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="调试结果">
          <el-tag :type="getResultColor(currentRecord.debug_result)">
            {{ currentRecord.debug_result_name }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="调试时间">
          {{ formatDateTime(currentRecord.debug_time) }}
        </el-descriptions-item>
        <el-descriptions-item label="调试人员">
          {{ currentRecord.debug_user_name || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="问题描述" :span="2">
          {{ currentRecord.debug_problem || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="解决方法" :span="2">
          {{ currentRecord.solve_method || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="校验证书" :span="2">
          <template v-if="currentRecord.check_certificate">
            <el-tag type="success">{{ currentRecord.check_certificate }}</el-tag>
          </template>
          <span v-else>-</span>
        </el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">
          {{ currentRecord.remark || '-' }}
        </el-descriptions-item>
      </el-descriptions>

      <!-- 复调记录 -->
      <el-divider v-if="reDebugRecords.length" content-position="left">
        复调记录
      </el-divider>
      <el-table v-if="reDebugRecords.length" :data="reDebugRecords" border size="small">
        <el-table-column prop="debug_type_name" label="调试类型" width="100" />
        <el-table-column prop="debug_time" label="复调时间" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.debug_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="debug_result_name" label="结果" width="80">
          <template #default="{ row }">
            <el-tag :type="getResultColor(row.debug_result)" size="small">
              {{ row.debug_result_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="debug_problem" label="问题描述" />
        <el-table-column prop="solve_method" label="解决方法" />
      </el-table>

      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button
          v-if="currentRecord?.debug_result === 'pending' && !currentRecord?.re_debug_record_id"
          type="warning"
          @click="handleReDebug(currentRecord); detailVisible = false"
        >
          提交复调
        </el-button>
        <el-button
          v-if="currentRecord?.debug_result === 'pass'"
          type="success"
          @click="handleGenerateCert(currentRecord); detailVisible = false"
        >
          生成证书
        </el-button>
      </template>
    </el-dialog>

    <!-- 复调对话框 -->
    <el-dialog v-model="reDebugVisible" title="提交复调" width="600px">
      <el-form ref="reDebugFormRef" :model="reDebugForm" :rules="reDebugRules" label-width="100px">
        <el-form-item label="调试类型">
          <el-tag>{{ currentRecord?.debug_type_name }}</el-tag>
        </el-form-item>
        <el-form-item label="问题描述">
          <div class="problem-info">{{ currentRecord?.debug_problem }}</div>
        </el-form-item>
        <el-divider />
        <el-form-item label="复调结果" prop="debug_result">
          <el-radio-group v-model="reDebugForm.debug_result">
            <el-radio label="pass">合格</el-radio>
            <el-radio label="fail">不合格</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="解决方法" prop="solve_method">
          <el-input
            v-model="reDebugForm.solve_method"
            type="textarea"
            :rows="3"
            placeholder="描述问题解决方法"
          />
        </el-form-item>
        <el-form-item label="校验证书" v-if="reDebugForm.debug_result === 'pass'">
          <el-input v-model="reDebugForm.check_certificate" placeholder="输入证书编号" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="reDebugForm.remark" type="textarea" :rows="2" placeholder="补充信息" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="reDebugVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmitReDebug">提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Refresh, Setting, Clock, CircleCheck, DataLine } from '@element-plus/icons-vue'
import { debugApi } from '@/api/debug'
import { calibrationApi } from '@/api/calibration'
import { formatDateTime } from '@/utils'
import { useRouter } from 'vue-router'

const router = useRouter()

const loading = ref(false)
const tableData = ref([])
const filterStatus = ref('')
const stats = reactive({
  total: 0,
  pending: 0,
  pass: 0
})
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const detailVisible = ref(false)
const reDebugVisible = ref(false)
const submitting = ref(false)
const currentRecord = ref(null)
const reDebugRecords = ref([])
const reDebugFormRef = ref(null)

const reDebugForm = reactive({
  debug_result: 'pass',
  solve_method: '',
  check_certificate: '',
  remark: ''
})

const reDebugRules = {
  debug_result: [
    { required: true, message: '请选择复调结果', trigger: 'change' }
  ],
  solve_method: [
    { required: true, message: '请填写解决方法', trigger: 'blur' }
  ]
}

// 调试类型颜色
const getDebugTypeColor = (type) => {
  const colors = {
    'initial': '',
    'aging': 'warning',
    'fine': 'success',
    'check': 'primary'
  }
  return colors[type] || 'info'
}

// 结果颜色
const getResultColor = (result) => {
  const colors = {
    'pass': 'success',
    'fail': 'danger',
    'pending': 'warning'
  }
  return colors[result] || 'info'
}

// 获取统计数据
const fetchStats = async () => {
  try {
    const res = await debugApi.list({ page_size: 1000 })
    const all = res.list || []
    stats.total = all.length
    stats.pending = all.filter(r => r.debug_result === 'pending').length
    stats.pass = all.filter(r => r.debug_result === 'pass').length
  } catch (error) {
    console.error('Fetch stats failed:', error)
  }
}

// 获取列表
const fetchData = async () => {
  loading.value = true
  try {
    const res = await debugApi.list({
      debug_result: filterStatus.value || undefined,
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

// 分页
const handleSizeChange = (val) => {
  pagination.pageSize = val
  fetchData()
}

const handlePageChange = (val) => {
  pagination.page = val
  fetchData()
}

// 查看详情
const handleView = async (row) => {
  currentRecord.value = row
  // TODO: 获取复调记录列表
  reDebugRecords.value = []
  detailVisible.value = true
}

// 提交复调
const handleReDebug = (row) => {
  currentRecord.value = row
  reDebugForm.debug_result = 'pass'
  reDebugForm.solve_method = ''
  reDebugForm.check_certificate = ''
  reDebugForm.remark = ''
  reDebugVisible.value = true
}

// 提交复调表单
const handleSubmitReDebug = async () => {
  const valid = await reDebugFormRef.value.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    await debugApi.reDebug({
      original_debug_id: currentRecord.value.id,
      debug_result: reDebugForm.debug_result,
      solve_method: reDebugForm.solve_method,
      check_certificate: reDebugForm.check_certificate || undefined,
      remark: reDebugForm.remark
    })

    ElMessage.success('复调记录已提交')
    reDebugVisible.value = false
    fetchData()
    fetchStats()
  } catch (error) {
    console.error('Submit failed:', error)
    ElMessage.error(error.message || '提交失败')
  } finally {
    submitting.value = false
  }
}

// 生成证书
const handleGenerateCert = (row) => {
  // 跳转到证书上传页面，预填设备序列号
  router.push({
    path: '/calibration/upload',
    query: {
      device_serial: row.device_serial
    }
  })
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

.header-actions {
  display: flex;
  align-items: center;
}

.problem-info {
  padding: 10px;
  background: #f5f7fa;
  border-radius: 4px;
  color: #606266;
}
</style>
