<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">设备台账</h2>
      <div class="header-actions">
        <el-button type="warning" @click="handleWarning">
          <el-icon><Warning /></el-icon>
          设备预警
        </el-button>
        <el-button type="primary" @click="handleCreate">
          <el-icon><Plus /></el-icon>
          新建设备
        </el-button>
      </div>
    </div>

    <!-- 搜索区域 -->
    <el-card class="search-card">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="设备编码">
          <el-input v-model="searchForm.equipmentCode" placeholder="请输入设备编码" clearable />
        </el-form-item>
        <el-form-item label="设备名称">
          <el-input v-model="searchForm.equipmentName" placeholder="请输入设备名称" clearable />
        </el-form-item>
        <el-form-item label="设备类型">
          <el-select v-model="searchForm.equipmentType" placeholder="请选择" clearable style="width: 150px">
            <el-option v-for="item in EQUIPMENT_TYPES" :key="item.value" :label="item.label" :value="item.value" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="请选择" clearable>
            <el-option v-for="item in EQUIPMENT_STATUS" :key="item.value" :label="item.label" :value="item.value" />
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
        <el-table-column prop="equipment_code" label="设备编码" width="150" />
        <el-table-column prop="equipment_name" label="设备名称" min-width="150" />
        <el-table-column prop="equipment_type" label="设备类型" width="120">
          <template #default="{ row }">
            {{ getTypeName(row.equipment_type) }}
          </template>
        </el-table-column>
        <el-table-column prop="model" label="型号" width="120" />
        <el-table-column prop="serial_no" label="序列号" width="150" />
        <el-table-column prop="location" label="安装位置" width="120" />
        <el-table-column prop="status" label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">
              {{ getStatusName(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="warranty_end" label="保修截止" width="120" />
        <el-table-column label="操作" fixed="right" width="150">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleDetail(row)">详情</el-button>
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

    <!-- 新建/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="600px"
      @close="handleDialogClose"
    >
      <el-form ref="formRef" :model="formData" :rules="formRules" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="设备名称" prop="equipmentName">
              <el-input v-model="formData.equipmentName" placeholder="请输入设备名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="设备类型" prop="equipmentType">
              <el-select v-model="formData.equipmentType" placeholder="请选择" style="width: 100%">
                <el-option v-for="item in EQUIPMENT_TYPES" :key="item.value" :label="item.label" :value="item.value" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="型号">
              <el-input v-model="formData.model" placeholder="请输入型号" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="制造商">
              <el-input v-model="formData.manufacturer" placeholder="请输入制造商" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="序列号">
              <el-input v-model="formData.serialNo" placeholder="请输入序列号" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="安装位置">
              <el-input v-model="formData.location" placeholder="请输入安装位置" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="采购日期">
              <el-date-picker v-model="formData.purchaseDate" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="保修截止">
              <el-date-picker v-model="formData.warrantyEnd" type="date" placeholder="选择日期" value-format="YYYY-MM-DD" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="状态">
              <el-select v-model="formData.status" style="width: 100%">
                <el-option v-for="item in EQUIPMENT_STATUS" :key="item.value" :label="item.label" :value="item.value" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="备注">
          <el-input v-model="formData.remark" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>

    <!-- 预警对话框 -->
    <el-dialog v-model="warningDialogVisible" title="设备预警" width="600px">
      <el-alert v-if="warnings.length === 0" type="success" :closable="false">
        暂无设备预警
      </el-alert>
      <el-table v-else :data="warnings" style="width: 100%">
        <el-table-column prop="equipment_code" label="设备编码" width="150" />
        <el-table-column prop="equipment_name" label="设备名称" min-width="150" />
        <el-table-column prop="type" label="预警类型" width="120">
          <template #default="{ row }">
            <el-tag :type="row.type === 'warranty_expiring' ? 'warning' : 'danger'" size="small">
              {{ row.type === 'warranty_expiring' ? '保修到期' : '保养逾期' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="message" label="预警信息" min-width="200" />
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Warning } from '@element-plus/icons-vue'
import { equipmentApi } from '@/api/equipment'

const router = useRouter()

const EQUIPMENT_TYPES = [
  { value: 'formation', label: '化成分容设备' },
  { value: 'testing', label: '检测设备' },
  { value: 'assembly', label: '装配设备' },
  { value: 'auxiliary', label: '辅助设备' }
]

const EQUIPMENT_STATUS = [
  { value: 0, label: '闲置' },
  { value: 1, label: '在用' },
  { value: 2, label: '维修' },
  { value: 3, label: '报废' }
]

const getTypeName = (type) => {
  const item = EQUIPMENT_TYPES.find(t => t.value === type)
  return item ? item.label : type || '-'
}

const getStatusName = (status) => {
  const item = EQUIPMENT_STATUS.find(s => s.value === status)
  return item ? item.label : '未知'
}

const getStatusType = (status) => {
  if (status === 0) return 'info'
  if (status === 1) return 'success'
  if (status === 2) return 'warning'
  if (status === 3) return 'danger'
  return 'info'
}

const loading = ref(false)
const tableData = ref([])
const warnings = ref([])
const searchForm = reactive({
  equipmentCode: '',
  equipmentName: '',
  equipmentType: '',
  status: null
})
const pagination = reactive({
  page: 1,
  pageSize: 20,
  total: 0
})

const dialogVisible = ref(false)
const dialogTitle = ref('新建设备')
const formRef = ref(null)
const formData = reactive({
  equipmentName: '',
  equipmentType: '',
  model: '',
  manufacturer: '',
  serialNo: '',
  purchaseDate: '',
  warrantyEnd: '',
  location: '',
  status: 0,
  remark: ''
})
const formRules = {
  equipmentName: [{ required: true, message: '请输入设备名称', trigger: 'blur' }],
  equipmentType: [{ required: true, message: '请选择设备类型', trigger: 'change' }]
}

const warningDialogVisible = ref(false)

const fetchData = async () => {
  loading.value = true
  try {
    const res = await equipmentApi.list({
      equipment_code: searchForm.equipmentCode || undefined,
      equipment_name: searchForm.equipmentName || undefined,
      equipment_type: searchForm.equipmentType || undefined,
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
  searchForm.equipmentCode = ''
  searchForm.equipmentName = ''
  searchForm.equipmentType = ''
  searchForm.status = null
  handleSearch()
}

const handleCreate = () => {
  dialogTitle.value = '新建设备'
  dialogVisible.value = true
}

const handleDetail = (row) => {
  router.push(`/equipment/${row.id}`)
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该设备吗？', '删除设备', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await equipmentApi.delete(row.id)
    ElMessage.success('设备已删除')
    fetchData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Delete failed:', error)
    }
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (valid) {
      try {
        await equipmentApi.create({
          equipment_name: formData.equipmentName,
          equipment_type: formData.equipmentType,
          model: formData.model,
          manufacturer: formData.manufacturer,
          serial_no: formData.serialNo,
          purchase_date: formData.purchaseDate || undefined,
          warranty_end: formData.warrantyEnd || undefined,
          location: formData.location,
          status: formData.status,
          remark: formData.remark
        })
        ElMessage.success('设备已创建')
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
  formData.equipmentName = ''
  formData.equipmentType = ''
  formData.model = ''
  formData.manufacturer = ''
  formData.serialNo = ''
  formData.purchaseDate = ''
  formData.warrantyEnd = ''
  formData.location = ''
  formData.status = 0
  formData.remark = ''
}

const handleWarning = async () => {
  try {
    const res = await equipmentApi.getWarnings()
    warnings.value = res || []
    warningDialogVisible.value = true
  } catch (error) {
    console.error('Get warnings failed:', error)
  }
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
.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.page-title {
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 8px;
}

.search-card {
  margin-bottom: 20px;
}
</style>
