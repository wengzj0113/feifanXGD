<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">工单管理</h2>
      <el-button type="primary" @click="handleCreate">
        <el-icon><Plus /></el-icon>
        创建工单
      </el-button>
      <el-button type="success" @click="router.push('/print-label/work-order')">
        <el-icon><Printer /></el-icon>
        标签打印
      </el-button>
    </div>

    <!-- 搜索区域 -->
    <el-card class="search-card">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="工单编号">
          <el-input v-model="searchForm.woCode" placeholder="请输入工单编号" clearable />
        </el-form-item>
        <el-form-item label="设备序列号">
          <el-input v-model="searchForm.deviceSerial" placeholder="请输入设备序列号" clearable />
        </el-form-item>
        <el-form-item label="生产类型">
          <el-select v-model="searchForm.productionType" placeholder="请选择" clearable style="width: 150px">
            <el-option v-for="item in PRODUCTION_TYPES" :key="item.value" :label="item.label.split(' ')[0]" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable>
            <el-option v-for="item in WORK_ORDER_STATUS" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch">查询</el-button>
          <el-button @click="handleReset">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 列表区域 -->
    <el-card>
      <el-table :data="tableData" v-loading="loading" style="width: 100%">
        <el-table-column prop="wo_code" label="工单编号" width="160" />
        <el-table-column prop="device_serial" label="设备序列号" width="180" />
        <el-table-column prop="device_type" label="设备类型" width="100">
          <template #default="{ row }">
            {{ getDeviceTypeName(row.device_type) }}
          </template>
        </el-table-column>
        <el-table-column prop="product_model" label="产品型号" width="130">
          <template #default="{ row }">
            {{ row.product_model || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="production_type" label="生产类型" width="90">
          <template #default="{ row }">
            <el-tag v-if="row.production_type === 'MTO'" type="warning" size="small">MTO</el-tag>
            <el-tag v-else-if="row.production_type === 'MTS'" type="success" size="small">MTS</el-tag>
            <el-tag v-else type="info" size="small">ATO</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="priority" label="优先级" width="80">
          <template #default="{ row }">
            <el-tag :type="row.priority === 1 ? 'danger' : row.priority === 2 ? 'warning' : row.priority === 3 ? 'warning' : 'info'">
              {{ getPriorityLabel(row.priority) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">
              {{ getStatusName(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="plan_start_date" label="计划开始" width="110" />
        <el-table-column prop="plan_end_date" label="计划结束" width="110" />
        <el-table-column prop="create_time" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.create_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="180">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleDetail(row)">详情</el-button>
            <el-button type="primary" link v-if="row.status === 0" @click="handleIssue(row)">下发</el-button>
            <el-button type="primary" link @click="handleTrace(row)">追溯</el-button>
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
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Plus, Printer } from '@element-plus/icons-vue'
import { workOrderApi } from '@/api/workOrder'
import { useDictStore } from '@/stores/dict'
import { formatDateTime } from '@/utils'
import { WORK_ORDER_STATUS, DEVICE_TYPES, PRODUCTION_TYPES } from '@/utils/const'

const router = useRouter()
const dictStore = useDictStore()

const loading = ref(false)
const tableData = ref([])
const searchForm = reactive({
  woCode: '',
  deviceSerial: '',
  productionType: '',
  status: null
})
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const getDeviceTypeName = (type) => dictStore.getDeviceTypeName(type)
const getStatusName = (status) => dictStore.getWorkOrderStatusName(status)
const getStatusType = (status) => dictStore.getWorkOrderStatusType(status)
const getPriorityLabel = (priority) => {
  if (priority === 1) return '紧急'
  if (priority === 2) return '高'
  if (priority === 3) return '中'
  if (priority === 4) return '低'
  return '最低'
}

const fetchData = async () => {
  loading.value = true
  try {
    const res = await workOrderApi.list({
      wo_code: searchForm.woCode || undefined,
      device_serial: searchForm.deviceSerial || undefined,
      production_type: searchForm.productionType || undefined,
      status: searchForm.status,
      page: pagination.page,
      page_size: pagination.pageSize
    })
    tableData.value = res.list
    pagination.total = res.pagination.total
  } catch (error) {
    console.error('Fetch data failed:', error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.page = 1
  fetchData()
}

const handleReset = () => {
  searchForm.woCode = ''
  searchForm.deviceSerial = ''
  searchForm.productionType = ''
  searchForm.status = null
  handleSearch()
}

const handleCreate = () => {
  router.push('/work-order/create')
}

const handleDetail = (row) => {
  router.push(`/work-order/${row.id}`)
}

const handleIssue = async (row) => {
  try {
    await workOrderApi.issue({ wo_id: row.id })
    ElMessage.success('工单已下发')
    fetchData()
  } catch (error) {
    console.error('Issue failed:', error)
  }
}

const handleTrace = (row) => {
  router.push(`/work-order/${row.id}`)
}

const handleSizeChange = (val) => {
  pagination.pageSize = val
  fetchData()
}

const handlePageChange = (val) => {
  pagination.page = val
  fetchData()
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.search-card {
  margin-bottom: 20px;
}
</style>
