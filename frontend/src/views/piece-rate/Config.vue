<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">计件工资配置</h2>
      <el-button type="primary" @click="handleCreate">
        <el-icon><Plus /></el-icon>
        新建配置
      </el-button>
    </div>

    <!-- 搜索区域 -->
    <el-card class="search-card">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="工序编码">
          <el-input v-model="searchForm.processCode" placeholder="请输入工序编码" clearable />
        </el-form-item>
        <el-form-item label="设备类型">
          <el-select v-model="searchForm.deviceType" placeholder="请选择" clearable style="width: 150px">
            <el-option v-for="item in DEVICE_TYPES" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable>
            <el-option :value="1" label="启用" />
            <el-option :value="0" label="禁用" />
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
        <el-table-column prop="process_code" label="工序编码" width="150" />
        <el-table-column prop="process_name" label="工序名称" min-width="150" />
        <el-table-column prop="device_type" label="设备类型" width="120">
          <template #default="{ row }">
            {{ getDeviceTypeName(row.device_type) }}
          </template>
        </el-table-column>
        <el-table-column prop="unit_price" label="单件工资" width="120" align="right">
          <template #default="{ row }">
            ¥{{ row.unit_price.toFixed(4) }}
          </template>
        </el-table-column>
        <el-table-column prop="unit" label="单位" width="80" align="center" />
        <el-table-column prop="effective_date" label="生效日期" width="120" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'info'" size="small">
              {{ row.status === 1 ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注" min-width="120" show-overflow-tooltip />
        <el-table-column label="操作" fixed="right" width="180">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
            <el-button :type="row.status === 1 ? 'warning' : 'success'" link @click="handleToggleStatus(row)">
              {{ row.status === 1 ? '禁用' : '启用' }}
            </el-button>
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
      width="500px"
      @close="handleDialogClose"
    >
      <el-form ref="formRef" :model="formData" :rules="formRules" label-width="100px">
        <el-form-item label="工序编码" prop="processCode">
          <el-input v-model="formData.processCode" placeholder="请输入工序编码" />
        </el-form-item>
        <el-form-item label="工序名称" prop="processName">
          <el-input v-model="formData.processName" placeholder="请输入工序名称" />
        </el-form-item>
        <el-form-item label="设备类型">
          <el-select v-model="formData.deviceType" placeholder="请选择（可选）" clearable style="width: 100%">
            <el-option v-for="item in DEVICE_TYPES" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="单件工资" prop="unitPrice">
          <el-input-number v-model="formData.unitPrice" :min="0" :precision="4" style="width: 100%" />
        </el-form-item>
        <el-form-item label="单位">
          <el-select v-model="formData.unit" style="width: 100%">
            <el-option value="PCS" label="PCS" />
            <el-option value="SET" label="SET" />
            <el-option value="KG" label="KG" />
            <el-option value="M" label="M" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="formData.remark" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { pieceRateApi } from '@/api/pieceRate'
import { DEVICE_TYPES } from '@/utils/const'

const getDeviceTypeName = (type) => {
  const item = DEVICE_TYPES.find(t => t.value === type)
  return item ? item.label : type || '-'
}

const loading = ref(false)
const tableData = ref([])
const searchForm = reactive({
  processCode: '',
  deviceType: '',
  status: null
})
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const dialogVisible = ref(false)
const dialogTitle = ref('新建配置')
const editingId = ref(null)
const formRef = ref(null)
const formData = reactive({
  processCode: '',
  processName: '',
  deviceType: '',
  unitPrice: 0,
  unit: 'PCS',
  remark: ''
})
const formRules = {
  processCode: [{ required: true, message: '请输入工序编码', trigger: 'blur' }],
  processName: [{ required: true, message: '请输入工序名称', trigger: 'blur' }],
  unitPrice: [{ required: true, message: '请输入单件工资', trigger: 'blur' }]
}

const fetchData = async () => {
  loading.value = true
  try {
    const res = await pieceRateApi.listConfigs({
      process_code: searchForm.processCode || undefined,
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
  searchForm.processCode = ''
  searchForm.deviceType = ''
  searchForm.status = null
  handleSearch()
}

const handleCreate = () => {
  dialogTitle.value = '新建配置'
  editingId.value = null
  dialogVisible.value = true
}

const handleEdit = (row) => {
  dialogTitle.value = '编辑配置'
  editingId.value = row.id
  formData.processCode = row.process_code
  formData.processName = row.process_name
  formData.deviceType = row.device_type || ''
  formData.unitPrice = row.unit_price
  formData.unit = row.unit
  formData.remark = row.remark || ''
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (valid) {
      try {
        if (editingId.value) {
          await pieceRateApi.updateConfig(editingId.value, formData)
          ElMessage.success('配置已更新')
        } else {
          await pieceRateApi.createConfig(formData)
          ElMessage.success('配置已创建')
        }
        dialogVisible.value = false
        fetchData()
      } catch (error) {
        console.error('Submit failed:', error)
      }
    }
  })
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该配置吗？', '删除配置', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await pieceRateApi.deleteConfig(row.id)
    ElMessage.success('配置已删除')
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Delete failed:', error)
    }
  }
}

const handleToggleStatus = async (row) => {
  try {
    const newStatus = row.status === 1 ? 0 : 1
    await pieceRateApi.updateConfig(row.id, { status: newStatus })
    ElMessage.success(`配置已${newStatus === 1 ? '启用' : '禁用'}`)
    fetchData()
  } catch (error) {
    console.error('Toggle status failed:', error)
  }
}

const handleDialogClose = () => {
  formRef.value?.resetFields()
  formData.processCode = ''
  formData.processName = ''
  formData.deviceType = ''
  formData.unitPrice = 0
  formData.unit = 'PCS'
  formData.remark = ''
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
