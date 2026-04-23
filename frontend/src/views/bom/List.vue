<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">物料BOM管理</h2>
      <div style="display: flex; gap: 8px">
        <el-button type="success" @click="showImportDialog = true">
          <el-icon><Upload /></el-icon>
          从文件导入
        </el-button>
        <el-button type="primary" @click="handleCreate">
          <el-icon><Plus /></el-icon>
          新建BOM
        </el-button>
      </div>
    </div>

    <!-- 搜索区域 -->
    <el-card class="search-card">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="BOM编码">
          <el-input v-model="searchForm.bomCode" placeholder="请输入BOM编码" clearable />
        </el-form-item>
        <el-form-item label="产品型号">
          <el-input v-model="searchForm.productModel" placeholder="请输入产品型号" clearable />
        </el-form-item>
        <el-form-item label="设备类型">
          <el-select v-model="searchForm.deviceType" placeholder="请选择" clearable style="width: 150px">
            <el-option v-for="item in DEVICE_TYPES" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable>
            <el-option v-for="item in BOM_STATUS" :key="item.value" :label="item.label" :value="item.value" />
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
        <el-table-column prop="bom_code" label="BOM编码" width="150" />
        <el-table-column prop="product_model" label="产品型号" width="130">
          <template #default="{ row }">
            {{ row.product_model || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="device_type" label="设备类型" width="120">
          <template #default="{ row }">
            {{ getDeviceTypeName(row.device_type) }}
          </template>
        </el-table-column>
        <el-table-column prop="version" label="版本" width="80" />
        <el-table-column prop="status" label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">
              {{ getStatusName(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="item_count" label="物料数量" width="100" align="center" />
        <el-table-column prop="remark" label="备注" min-width="120" show-overflow-tooltip />
        <el-table-column prop="create_user_name" label="创建人" width="100" />
        <el-table-column prop="create_time" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.create_time) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" fixed="right" width="200">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleDetail(row)">详情</el-button>
            <el-button type="primary" link @click="handleCopy(row)">复制</el-button>
            <el-button type="danger" link v-if="row.status !== 1" @click="handleDelete(row)">删除</el-button>
            <el-button type="success" link v-if="row.status === 0" @click="handleActivate(row)">生效</el-button>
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

    <!-- 新建/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="600px"
      @close="handleDialogClose"
    >
      <el-form ref="formRef" :model="formData" :rules="formRules" label-width="100px">
        <el-form-item label="产品型号" prop="productModel">
          <el-input v-model="formData.productModel" placeholder="请输入产品型号" />
        </el-form-item>
        <el-form-item label="设备类型" prop="deviceType">
          <el-select v-model="formData.deviceType" placeholder="请选择设备类型" style="width: 100%">
            <el-option v-for="item in DEVICE_TYPES" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="版本" prop="version">
          <el-input v-model="formData.version" placeholder="如 V1.0" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="formData.remark" type="textarea" :rows="3" placeholder="请输入备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>

    <!-- 导入对话框 -->
    <ImportDialog v-model="showImportDialog" @success="handleImportSuccess" />
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Upload } from '@element-plus/icons-vue'
import { bomApi } from '@/api/bom'
import { formatDateTime } from '@/utils'
import { DEVICE_TYPES } from '@/utils/const'
import ImportDialog from './ImportDialog.vue'

const router = useRouter()

const BOM_STATUS = [
  { value: 0, label: '草稿' },
  { value: 1, label: '生效' },
  { value: 2, label: '停用' }
]

const getDeviceTypeName = (type) => {
  const item = DEVICE_TYPES.find(t => t.value === type)
  return item ? item.label : type || '-'
}

const getStatusName = (status) => {
  const item = BOM_STATUS.find(s => s.value === status)
  return item ? item.label : '未知'
}

const getStatusType = (status) => {
  if (status === 0) return 'info'
  if (status === 1) return 'success'
  if (status === 2) return 'warning'
  return 'info'
}

const loading = ref(false)
const tableData = ref([])
const searchForm = reactive({
  bomCode: '',
  productModel: '',
  deviceType: '',
  status: null
})
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const dialogVisible = ref(false)
const dialogTitle = ref('新建BOM')
const formRef = ref(null)
const showImportDialog = ref(false)
const formData = reactive({
  productModel: '',
  deviceType: '',
  version: 'V1.0',
  remark: ''
})
const formRules = {
  deviceType: [{ required: true, message: '请选择设备类型', trigger: 'change' }]
}

const fetchData = async () => {
  loading.value = true
  try {
    const res = await bomApi.list({
      bom_code: searchForm.bomCode || undefined,
      product_model: searchForm.productModel || undefined,
      device_type: searchForm.deviceType || undefined,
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
  searchForm.bomCode = ''
  searchForm.productModel = ''
  searchForm.deviceType = ''
  searchForm.status = null
  handleSearch()
}

const handleCreate = () => {
  dialogTitle.value = '新建BOM'
  dialogVisible.value = true
}

const handleDetail = (row) => {
  router.push(`/bom/${row.id}`)
}

const handleCopy = async (row) => {
  try {
    await ElMessageBox.confirm('确定要复制该BOM吗？', '复制BOM', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'info'
    })
    const res = await bomApi.copy({ bom_id: row.id })
    ElMessage.success(`BOM已复制，新编码：${res.bom_code}`)
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Copy failed:', error)
    }
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该BOM吗？此操作不可恢复。', '删除BOM', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await bomApi.delete(row.id)
    ElMessage.success('BOM已删除')
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Delete failed:', error)
    }
  }
}

const handleActivate = async (row) => {
  try {
    await bomApi.update(row.id, { status: 1 })
    ElMessage.success('BOM已生效')
    fetchData()
  } catch (error) {
    console.error('Activate failed:', error)
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (valid) {
      try {
        await bomApi.create(formData)
        ElMessage.success('BOM创建成功')
        dialogVisible.value = false
        fetchData()
      } catch (error) {
        console.error('Create failed:', error)
      }
    }
  })
}

const handleDialogClose = () => {
  formRef.value?.resetFields()
  formData.productModel = ''
  formData.deviceType = ''
  formData.version = 'V1.0'
  formData.remark = ''
}

const handleImportSuccess = (result) => {
  ElMessage.success(`导入成功：BOM ${result.bom_code}，共 ${result.item_count} 条物料`)
  fetchData()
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
