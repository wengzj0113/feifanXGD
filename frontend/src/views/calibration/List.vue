<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">校验证书管理</h2>
      <el-button type="primary" @click="router.push('/calibration/upload')">
        <el-icon><Upload /></el-icon>
        上传证书
      </el-button>
    </div>

    <!-- 搜索区域 -->
    <el-card class="search-card">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="设备序列号">
          <el-input v-model="searchForm.deviceSerial" placeholder="输入设备序列号" clearable />
        </el-form-item>
        <el-form-item label="校验结果">
          <el-select v-model="searchForm.result" placeholder="请选择" clearable>
            <el-option label="合格" value="pass" />
            <el-option label="不合格" value="fail" />
            <el-option label="待检" value="pending" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable>
            <el-option label="有效" :value="1" />
            <el-option label="无效" :value="0" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 证书列表 -->
    <el-card>
      <el-table :data="tableData" v-loading="loading" stripe border>
        <el-table-column prop="certificate_no" label="证书编号" width="180" />
        <el-table-column prop="device_serial" label="设备序列号" width="180">
          <template #default="{ row }">
            <el-link type="primary" @click="handleView(row)">{{ row.device_serial }}</el-link>
          </template>
        </el-table-column>
        <el-table-column prop="calibration_date" label="校验日期" width="120">
          <template #default="{ row }">
            {{ formatDate(row.calibration_date) }}
          </template>
        </el-table-column>
        <el-table-column prop="calibration_org" label="校验机构" width="150" show-overflow-tooltip />
        <el-table-column prop="result" label="校验结果" width="100">
          <template #default="{ row }">
            <el-tag :type="getResultType(row.result)" size="small">
              {{ row.result_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="valid_until" label="有效期至" width="120">
          <template #default="{ row }">
            <span :class="{ 'text-danger': isExpiringSoon(row.valid_until) }">
              {{ formatDate(row.valid_until) || '永久' }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="accuracy_class" label="精度等级" width="100" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'info'" size="small">
              {{ row.status === 1 ? '有效' : '无效' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="证书文件" width="100" align="center">
          <template #default="{ row }">
            <el-button
              v-if="row.file_path"
              type="primary"
              link
              @click="handlePreview(row)"
            >
              <el-icon><Document /></el-icon>
              查看
            </el-button>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="150" align="center">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">详情</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="handleSizeChange"
        @current-change="handlePageChange"
        style="margin-top: 20px; justify-content: flex-end"
      />
    </el-card>

    <!-- 详情对话框 -->
    <el-dialog v-model="detailDialogVisible" title="校验证书详情" width="700px">
      <el-descriptions v-if="currentCert" :column="2" border>
        <el-descriptions-item label="证书编号" :span="2">
          <strong>{{ currentCert.certificate_no }}</strong>
        </el-descriptions-item>
        <el-descriptions-item label="设备序列号">
          {{ currentCert.device_serial }}
        </el-descriptions-item>
        <el-descriptions-item label="校验结果">
          <el-tag :type="getResultType(currentCert.result)">
            {{ currentCert.result_name }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="校验日期">
          {{ formatDateTime(currentCert.calibration_date) }}
        </el-descriptions-item>
        <el-descriptions-item label="校验机构">
          {{ currentCert.calibration_org || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="精度等级">
          {{ currentCert.accuracy_class || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="校验员">
          {{ currentCert.calibrator || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="复核员">
          {{ currentCert.reviewer || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="有效期至">
          {{ formatDate(currentCert.valid_until) || '永久' }}
        </el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag :type="currentCert.status === 1 ? 'success' : 'info'">
            {{ currentCert.status === 1 ? '有效' : '无效' }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">
          {{ currentCert.remark || '-' }}
        </el-descriptions-item>
        <el-descriptions-item label="证书文件" :span="2">
          <template v-if="currentCert.file_path">
            <el-button type="primary" @click="handlePreview(currentCert)">
              <el-icon><Document /></el-icon>
              查看证书
            </el-button>
          </template>
          <span v-else>-</span>
        </el-descriptions-item>
      </el-descriptions>

      <!-- 关联调试记录 -->
      <el-divider v-if="currentCert.debug_records?.length" content-position="left">
        关联调试记录
      </el-divider>
      <el-table
        v-if="currentCert.debug_records?.length"
        :data="currentCert.debug_records"
        size="small"
        border
      >
        <el-table-column prop="debug_type" label="调试类型" width="100" />
        <el-table-column prop="debug_result" label="结果" width="80" />
        <el-table-column prop="debug_time" label="调试时间" width="160">
          <template #default="{ row }">
            {{ formatDateTime(row.debug_time) }}
          </template>
        </el-table-column>
      </el-table>

      <template #footer>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Upload, Document } from '@element-plus/icons-vue'
import calibrationApi from '@/api/calibration'
import { formatDateTime, formatDate } from '@/utils'

const router = useRouter()

const loading = ref(false)
const tableData = ref([])
const searchForm = reactive({
  deviceSerial: '',
  result: '',
  status: null
})
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const detailDialogVisible = ref(false)
const currentCert = ref(null)

// 获取校验结果标签类型
const getResultType = (result) => {
  const types = {
    'pass': 'success',
    'fail': 'danger',
    'pending': 'warning'
  }
  return types[result] || 'info'
}

// 判断是否即将过期（30天内）
const isExpiringSoon = (date) => {
  if (!date) return false
  const validDate = new Date(date)
  const now = new Date()
  const diffDays = (validDate - now) / (1000 * 60 * 60 * 24)
  return diffDays > 0 && diffDays <= 30
}

// 获取证书列表
const fetchData = async () => {
  loading.value = true
  try {
    const res = await calibrationApi.list({
      device_serial: searchForm.deviceSerial || undefined,
      result: searchForm.result || undefined,
      status: searchForm.status,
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
  searchForm.result = ''
  searchForm.status = null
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

// 查看详情
const handleView = async (row) => {
  try {
    const res = await calibrationApi.detail(row.id)
    currentCert.value = res
    detailDialogVisible.value = true
  } catch (error) {
    console.error('Fetch detail failed:', error)
  }
}

// 预览证书
const handlePreview = (row) => {
  // 打开新窗口预览或下载
  const baseUrl = import.meta.env.VITE_API_BASE_URL || '/api'
  const token = localStorage.getItem('token')
  const url = `${baseUrl}/upload/files/${row.file_path}?token=${token}`
  window.open(url, '_blank')
}

// 删除
const handleDelete = (row) => {
  ElMessageBox.confirm(
    `确定要删除证书"${row.certificate_no}"吗？删除后可在回收站恢复。`,
    '删除确认',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    try {
      await calibrationApi.delete(row.id)
      ElMessage.success('删除成功')
      fetchData()
    } catch (error) {
      console.error('Delete failed:', error)
    }
  }).catch(() => {})
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.search-card {
  margin-bottom: 20px;
}

.text-danger {
  color: #f56c6c;
  font-weight: 500;
}
</style>
